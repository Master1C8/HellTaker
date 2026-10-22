using System.Reflection;
using System.Reflection.Emit;
using System.Reflection.Metadata;
using System.Reflection.Metadata.Ecma335;
using System.Reflection.PortableExecutable;
using var file=File.OpenRead(args[0]);
using var pe=new PEReader(file);
var md=pe.GetMetadataReader();
if(args.Length>=2 && args[1]=="--fields") {
 var provider=new MetadataTypeNames();
 var rows=md.TypeDefinitions.Select(h=>{
  var td=md.GetTypeDefinition(h);
  return new {name=md.GetString(td.Name),ns=md.GetString(td.Namespace),
   baseType=td.BaseType.IsNil?null:provider.Name(md,td.BaseType),
   fields=td.GetFields().Select(fh=>{
    var fd=md.GetFieldDefinition(fh);
    return new {name=md.GetString(fd.Name),type=fd.DecodeSignature(provider,(object?)null),
     attributes=fd.Attributes.ToString(),
     customAttributes=fd.GetCustomAttributes().Select(ch=>{
      var ca=md.GetCustomAttribute(ch);
      return ca.Constructor.Kind==HandleKind.MemberReference
       ? provider.Name(md,md.GetMemberReference((MemberReferenceHandle)ca.Constructor).Parent)
       : ca.Constructor.Kind.ToString();}).ToArray()};}).ToArray()};});
 Console.WriteLine(System.Text.Json.JsonSerializer.Serialize(rows,new System.Text.Json.JsonSerializerOptions{WriteIndented=true}));
 return;
}
static string FullDefinedTypeName(MetadataReader reader,TypeDefinitionHandle h) {
 var td=reader.GetTypeDefinition(h);var parent=td.GetDeclaringType();
 return (parent.IsNil?"":FullDefinedTypeName(reader,parent)+"+")+reader.GetString(td.Name);
}
string DefinedTypeName(TypeDefinitionHandle h)=>FullDefinedTypeName(md!,h);
string TypeName(EntityHandle h) => h.Kind switch {
 HandleKind.TypeDefinition => DefinedTypeName((TypeDefinitionHandle)h),
 HandleKind.TypeReference => md.GetString(md.GetTypeReference((TypeReferenceHandle)h).Name),
 HandleKind.TypeSpecification => md.GetTypeSpecification((TypeSpecificationHandle)h).DecodeSignature(new MetadataTypeNames(),(object?)null), _ => h.Kind.ToString()};
string Token(int t) {try {if((t & unchecked((int)0xff000000))==0x70000000) return System.Text.Json.JsonSerializer.Serialize(md.GetUserString(MetadataTokens.UserStringHandle(t&0xffffff)));
 var h=MetadataTokens.EntityHandle(t);return h.Kind switch {
 HandleKind.MethodSpecification => Token(MetadataTokens.GetToken(md.GetMethodSpecification((MethodSpecificationHandle)h).Method))+"<"+string.Join(",",md.GetMethodSpecification((MethodSpecificationHandle)h).DecodeSignature(new MetadataTypeNames(),(object?)null))+">",
 HandleKind.MethodDefinition => TypeName(md.GetMethodDefinition((MethodDefinitionHandle)h).GetDeclaringType())+"::"+md.GetString(md.GetMethodDefinition((MethodDefinitionHandle)h).Name),
 HandleKind.FieldDefinition => md.GetString(md.GetFieldDefinition((FieldDefinitionHandle)h).Name),
 HandleKind.MemberReference => TypeName(md.GetMemberReference((MemberReferenceHandle)h).Parent)+"::"+md.GetString(md.GetMemberReference((MemberReferenceHandle)h).Name),_=>TypeName(h)}; }catch{return $"0x{t:x8}";}}
var ops=typeof(OpCodes).GetFields(BindingFlags.Public|BindingFlags.Static).Where(f=>f.FieldType==typeof(OpCode)).Select(f=>(OpCode)f.GetValue(null)!).ToDictionary(o=>(ushort)o.Value);
foreach(var th in md.TypeDefinitions){var td=md.GetTypeDefinition(th);var tn=DefinedTypeName(th);
 if(args.Length<2){Console.WriteLine(tn);continue;}
 foreach(var mh in td.GetMethods()){var m=md.GetMethodDefinition(mh);var mn=md.GetString(m.Name);if(!(tn+"::"+mn).Contains(args[1],StringComparison.OrdinalIgnoreCase)||m.RelativeVirtualAddress==0)continue;
 Console.WriteLine($"\nMETHOD {tn}::{mn}");var code=pe.GetMethodBody(m.RelativeVirtualAddress).GetILBytes()!;int i=0;
 while(i<code.Length){int start=i;ushort b=code[i++];if(b==0xfe)b=(ushort)(0xfe00|code[i++]);var op=ops[b];string value="";int n=0;
 switch(op.OperandType){
 case OperandType.InlineNone:break;
 case OperandType.ShortInlineI: value=((sbyte)code[i]).ToString();n=1;break;
 case OperandType.ShortInlineVar:value=code[i].ToString();n=1;break;
 case OperandType.InlineVar:value=BitConverter.ToUInt16(code,i).ToString();n=2;break;
 case OperandType.InlineI:case OperandType.InlineBrTarget:value=BitConverter.ToInt32(code,i).ToString();n=4;break;
 case OperandType.ShortInlineBrTarget:value=((sbyte)code[i]).ToString();n=1;break;
 case OperandType.InlineString:case OperandType.InlineField:case OperandType.InlineMethod:case OperandType.InlineType:case OperandType.InlineTok:case OperandType.InlineSig:value=Token(BitConverter.ToInt32(code,i));n=4;break;
 case OperandType.ShortInlineR:value=BitConverter.ToSingle(code,i).ToString();n=4;break;
 case OperandType.InlineI8:value=BitConverter.ToInt64(code,i).ToString();n=8;break;
 case OperandType.InlineR:value=BitConverter.ToDouble(code,i).ToString();n=8;break;
 case OperandType.InlineSwitch:n=4+4*BitConverter.ToInt32(code,i);value="switch";break;
 default:throw new Exception(op.OperandType.ToString());}
 i+=n;Console.WriteLine($"{start:x4} {op.Name} {value}".TrimEnd());
 }
 }
}

sealed class MetadataTypeNames : ISignatureTypeProvider<string,object?> {
 public string Name(MetadataReader r,EntityHandle h)=>h.Kind switch {
  HandleKind.TypeDefinition=>GetTypeFromDefinition(r,(TypeDefinitionHandle)h,0),
  HandleKind.TypeReference=>GetTypeFromReference(r,(TypeReferenceHandle)h,0),
  _=>h.Kind.ToString()};
 public string GetArrayType(string t,ArrayShape s)=>t+"["+new string(',',s.Rank-1)+"]";
 public string GetByReferenceType(string t)=>t+"&";
 public string GetFunctionPointerType(MethodSignature<string> s)=>"function-pointer";
 public string GetGenericInstantiation(string t,System.Collections.Immutable.ImmutableArray<string> a)=>t+"<"+string.Join(",",a)+">";
 public string GetGenericMethodParameter(object? c,int i)=>"!!"+i;
 public string GetGenericTypeParameter(object? c,int i)=>"!"+i;
 public string GetModifiedType(string m,string t,bool required)=>t;
 public string GetPinnedType(string t)=>t;
 public string GetPointerType(string t)=>t+"*";
 public string GetPrimitiveType(PrimitiveTypeCode t)=>t.ToString();
 public string GetSZArrayType(string t)=>t+"[]";
 public string GetTypeFromDefinition(MetadataReader r,TypeDefinitionHandle h,byte k){var t=r.GetTypeDefinition(h);var ns=r.GetString(t.Namespace);return (ns==""?"":ns+".")+r.GetString(t.Name);}
 public string GetTypeFromReference(MetadataReader r,TypeReferenceHandle h,byte k){var t=r.GetTypeReference(h);var ns=r.GetString(t.Namespace);return (ns==""?"":ns+".")+r.GetString(t.Name);}
 public string GetTypeFromSpecification(MetadataReader r,object? c,TypeSpecificationHandle h,byte k)=>r.GetTypeSpecification(h).DecodeSignature(this,c);
}
