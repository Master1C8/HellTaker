from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/pt-BR');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('9',3,'''ACHOU MESMO QUE PODIA SIMPLESMENTE IR EMBORA?
DEPOIS DE TUDO QUE FEZ?
Você sentiu o frio cortante das correntes na pele. Depois veio o fogo, queimando a carne até os ossos.
Parecia ter morrido mil vezes. Mas, quando as chamas baixaram... De algum modo, ainda estava vivo.
ACABEI DE ENCONTRAR VOCÊ, INVASOR!
ENTÃO NÃO VÁ MORRER AGORA.
VAMOS PASSAR MUITO TEMPO JUNTOS, VOCÊ E EU.
ATIVEM A MÁQUINA DO PECADO! QUE HAJA SOFRIMENTO!''')
put('9_1',5,'''ESTÁ GOSTANDO DA MÁQUINA DO PECADO, INVASOR?
RENDA-SE E DEIXE QUE ELA O CONSUMA!
Não, espere! Não desista! Você tem que tirar a gente daqui!
E eu ainda estou esperando meu café.
ABANDONEM A ESPERANÇA! O DESTINO DELE ESTÁ SELADO!
Judgement, querida. Este homem talvez não saiba, mas pertence a mim. Pode fazer o favor de não danificá-lo?
SILÊNCIO! O TRABALHO DE VERDADE VAI COMEÇAR!''')
put('9_2',5,'''AS CORRENTES QUE O PRENDEM SÃO FEITAS DAQUILO QUE O TROUXE AQUI.
SEU EGO. SUA GANÂNCIA. SUA LUXÚRIA. VOCÊ É SEU PRÓPRIO TORTURADOR.
Chega! Alta Promotora, ordeno que pare imediatamente!
NENHUMA AUTORIDADE ESTÁ ACIMA DA PUNIÇÃO!
Continua, Judgement! Você tá arrasando!
Sim, por favor, continue. Até agora, isto merece A+.
Eu devia ser a porra da Rainha do Inferno! Por que ninguém nunca me escuta?''')
put('9_3',5,'''ACHA MESMO QUE PODE SE LIVRAR DESTAS ALGEMAS?
SAIBA QUE... A ESPERANÇA LEVA À DECEPÇÃO, E A DECEPÇÃO AO DESESPERO.
AS CORRENTES DO DESESPERO SÃO AS MAIS DELICIOSAS.
Você deve ser amaldiçoada, Malinka. Acabou de achar outro nerd, e ele já era.
Com a sorte que eu tenho, ele devia jogar de Necrópole mesmo.
Eu devia ter ficado com ele só pra mim...
SIM! ARREPENDA-SE DE TUDO QUE JÁ FEZ!
Adorei o que você fez no cabelo.
Essa roupa é de matar! Dez de dez!
MENTIRAAAAAAS! ELAS NÃO VÃO SALVAR VOCÊ DO SEU DESTINO!
Eu sei. Por isso posso ser sincero.
Também gostei muito das garras!
É MESMO? NESSE CASO, OBRIGADA! EU ACHO?
AGORA VOLTEMOS AO SOFRIMENTO!''')
put('9_4',2,'''ÚLTIMAS PALAVRAS ANTES DE COMEÇAR A DOR DE VERDADE?
Só me arrependo de não ter procurado você antes.
Ser punido por você faz todos os pecados valerem a pena.
PARE COM ESSA BAJULAÇÃO BARATA! ESTÁ DIFICULTANDO MEU TRABALHO!
Mas, caramba, seus olhos são incríveis.
Já falei o quanto adoro seu cabelo?
Olha. Não quero mesmo fazer isso. Mas o pacto foi selado. Nada vai impedir sua condenação.
Porém... Posso adiar seu tormento por alguns anos, se for embora e nunca mais perturbar o Inferno.
Nossos destinos são um só. Vou matá-lo, e você vai sofrer. Mas não precisa ser hoje...
ENTÃO CONSIDERE-SE SORTUDO E SUMA DA MINHA FRENTE!
...
... ...
... ... ...
EU DISSE QUE PODE IR! VÁ EMBORA!
O QUÊ? QUER ME CONVIDAR PARA SEU HARÉM? NÃO SEJA RIDÍCULO!
Dividiria o teto com uma encarnação imortal da dor, que jurou pelo sangue torturá-lo até a morte?
Não ia querer de outro jeito.
Acredite, já tenho piores no meu harém.
Espere. Está falando sério?
Já nos afastamos tanto do ritual correto que posso muito bem tentar.''')
put('9h',3,'''Se não consegue, pule pelo menu de pausa. Não quero ficar aqui o dia todo.
Olhe só esta bagunça. Parece que faz tempo que ninguém usa o portão do Inferno...
Fico me perguntando como você chegou aqui, para começar.
Parece que ele faz milagres. Afinal, de algum jeito tirou você do escritório.
Verdade. É o primeiro que não aceita a oferta de ser escravo.
Por um segundo, torci para que ele oferecesse isso a VOCÊ.
Justice... Não dê às pessoas ideias que vão acabar na morte delas.
Ah, qual é. Tenho certeza de que você ia gostar de brincar de empregada.''')
t=compile_wording(source,w,'pt-BR',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
