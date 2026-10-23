from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/pt-BR');assert not p.exists()
g=Path('data/games/helltaker/locales/pt-BR.json');gh=core.sha(g.read_bytes());assert gh==core.read_json('data/games/helltaker/review/locales/pt-BR.json')['localeSha256']
w={'locale':'pt-BR','sourceFingerprint':source['fingerprint'],'glossarySha256':gh,'headers':{},'shared':{},'files':{},'unchangedReasons':{}}
headers={
'Pandemonica, the Tired Demon':'Pandemonica, a Demônia Cansada',
'Azazel, the Curious Angel':'Azazel, o Anjo Curioso',
'Helltaker':'Helltaker',
'Cerberus, the Triple Demon':'Cerberus, a Demônia Tripla',
'Police':'Polícia',
'Justice, the Awesome Demon':'Justice, a Demônia Incrível',
'Lucifer, the CEO of Hell':'Lucifer, a Diretora Executiva do Inferno',
'Malina, the Sour Demon':'Malina, a Demônia Mal-Humorada',
'Modeus, the Lustful Demon':'Modeus, a Demônia Luxuriosa',
'Pandemonica, the Sadistic Demon':'Pandemonica, a Demônia Sádica',
'Judgement, the High Prosecutor':'Judgement, a Alta Promotora',
'Zdrada, the Bitch Demon':'Zdrada, a Demônia Vadia',
'Beelzebub, The Great Fly':'Beelzebub, A Grande Mosca',
'???':'???',
'Ancient Inscription':'Inscrição Antiga',
'Loremaster, the Science Demon':'Loremaster, a Demônia da Ciência',
'Lucifer, the Maid Demon':'Lucifer, a Demônia Empregada',
'Subject 67':'Cobaia 67',
'Justice, the Apple Pie Demon':'Justice, a Demônia da Torta de Maçã'}
w['headers']={'•  '+a+'  •':'•  '+b+'  •' for a,b in headers.items()}
for k,r in source['records'].items():
 if k in scope['included'] and r['text']=='•  Helltaker  •':w['unchangedReasons'][k]='Canonical proper name retained under the approved Brazilian Portuguese glossary.'
def put(file,start,text):
 w['files']['local/'+file+'.json']={str(start+i):v for i,v in enumerate(text.splitlines())}
put('1',2,'''Sou Pandemonica, do Atendimento ao Cliente do Inferno.
Em que posso servi-lo?
Podemos pensar em alguma coisa lá em casa.
Que tal eu servir VOCÊ, para variar?
Achou que sairia vivo do Inferno? Que ilusão.
Ela segurou seu rosto e quebrou seu pescoço com delicadeza profissional.
Que gentil da sua parte. Um café cairia muito bem.
Não sou eu mesma sem ele.''')
put('1h',2,'''Você quer um conselho, mas não tem a quem pedir.
Ainda não encontrou nenhuma demônia bonitinha.
E, por mais bonitinha que eu seja, sou apenas a narradora.
Vá encontrar donzelas dignas de um harém para poder atormentá-las pedindo conselhos à vontade.''')
put('2',2,'''Você e eu. Agora.
Fechado. Sem perguntas.
Sem tempo. Estou reunindo garotas.
Eles sempre dizem isso... e sempre tentam fugir.
Vou ter que quebrar seus joelhos, só por precaução.
Ela pegou uma marreta. Aquilo não ia ser nada bonito.
Um harém de demônias? Pobre idiota... Elas vão te despedaçar, e eu PRECISO ver isso.''')
put('2h',2,'''Já que estamos viajando juntos, posso aproveitar para fazer meu trabalho.
Notou quanta força de vontade é preciso para explorar o Inferno? Aqui, se ela acabar, o senhor morre.
Andar sobre espinhos gasta o dobro de força de vontade.
O truque é passar o mínimo de tempo possível sobre os espinhos.
Obrigada por contar com o Atendimento ao Cliente do Inferno.
De 1 a 10, qual é seu grau de satisfação com a ajuda recebida?
Agradecemos sua avaliação. Estamos aqui para servir.
Nossa... Nunca tinha recebido um dez...''')
put('3',2,'''Você é humano? Um humano de verdade? Por favor, leve a gente com você.
Fechado. Sem perguntas.
Está ficando fácil demais. Tenho perguntas.
Sim! Finalmente! É hora de corromper o mundo mortal!
Precisamos de um humano para atravessar o portão do Inferno. Mas você não precisa estar inteiro.
Elas avançaram como cães raivosos, latidos e tudo. Tamanha fofura lhe causou um ataque cardíaco.''')
put('3h',3,'''Conselho? Fácil. Pule todos os quebra-cabeças, reúna todas as vadias e vamos às verdadeiras atividades de harém.
Perdoe Modeus. A maioria das demônias é como ela. A sede de pecado está no nosso sangue, é difícil controlá-la.
Quanto ao quebra-cabeça... Tente não perder muito tempo chutando aqueles escravos mortos-vivos e tudo dará certo.''')
put('4',2,'''Ótimo, mais idiotas sem cérebro... Nunca vi essa sua cara feia.
Qual é o seu jogo?
Eu adoraria jogar com você.
Que delícia. Por favor, me xingue mais.
Jogar o quê... videogame? Claro, por que não. Contanto que você curta estratégia por turnos.
Maravilha. Só me faltava outro esquisito masoquista.
Ela fez um movimento cortante, e um jorro de sangue explodiu da sua garganta dilacerada.''')
put('4h',3,'''Não parece que o senhor precise de ajuda com este.
Ou só queria conversar?
Ei, está sentindo esse cheiro? Laranja, frutas vermelhas e... vodca?
Sem dúvida. Só pode ser Malina.
Ela se faz de difícil, mas talvez você consiga entendê-la.
Aí vamos sair todos juntos e vai ser DIVERTIDO!''')
put('5',2,'''E aí. Ouvi falar do seu harém. Tô dentro.
Espere. Sinto que vou me arrepender disso.
Nem é mais um harém. A gente só joga estratégia por turnos.
Puta merda. Deixa eu acabar com seu sofrimento.
Sua visão ficou turva. A última coisa que viu foi uma faca enterrada até o cabo entre suas costelas.
Que pena, vou assim mesmo. Vai, tenta me impedir.''')
put('5h',3,'''Quê? Nunca jogou um dungeon crawler de ritmo, não?
Se o ritmo dos espinhos não agrada, é só chutar umas pedras até ficar bom.
Este lugar fede a fumaça. Zdrada deve estar por perto.
Ah, não... Por favor, não...''')
put('6',2,'''Santo céu! O que um humano vivo estaria fazendo no Inferno? Muito incomum.
Procurando demônias.
Procurando anjos.
Não vai encontrar muitos aqui. Por sorte, conheço um lugar melhor.
Por favor, segure minha mão.
Quem diria que mentir levaria você para o céu.
Mas diga adeus ao seu harém de demônias.
Ah, você também? Deixe-me adivinhar: tese sobre Pecado Moderno? Ou Demonologia? Devíamos unir forças.''')
put('6h',4,'''Não vem me pedir dica de quebra-cabeça. Não sou nerd.
Vai se matar nuns espinhos, quem sabe. Ia ser divertido.
Minha irmã é sempre assim. Não acredito que você convidou ela...
Pois é. O que deu na sua cabeça, cara?
Mas ainda bem que convidou a Malinka.
Ela passa tempo demais sozinha, jogando os videogames mais nerds que eu já vi.
Dá pra calar a boca, por favor?
Sabe como ela fica excitada jogando?
Teve uma vez que ela...
Mate uma de nós. Eu ou ela. Por favor. Rápido.
*MATE AS DUAS*
*MATE-SE*
Deixe as duas em paz. Com o tempo, o senhor se acostuma.
O que você pensa que está fazendo? Ei! E-
Você não aguentava mais. Decidiu seguir o conselho de Zdrada e se matou nos espinhos.''')
put('7',2,'''E aí, você resolveu aquele quebra-cabeça? Incrível!
Deu trabalho. Quer entrar pro meu harém?
Eu só pulei pelo menu. Quer entrar pro meu harém?
Nem precisa perguntar. Eu nunca perderia uma festa.
É bem o tipo de coisa que eu faria.
Claro, vamos lá. Quanto mais gente, melhor, né?''')
put('7h',3,'''Este parece complicado. Talvez seja preciso testar para achar a ordem perfeita dos movimentos.
Fique à vontade. A senhorita Modeus está me contando sua visão bastante distorcida do amor.
...a coisa pode ficar violenta, então moderação é importante. As pessoas morrem se você amar demais.
Que fascinante. Por favor, continue. Quero saber todos os detalhes.''')
put('8',2,'''Enfim nos encontramos. Você provou seu valor ao superar todos os meus desafios.
Entregue sua alma a mim, e farei de você meu escravo mais precioso.
Sim, minha rainha!
Não, obrigado. Mas pode entrar pro meu harém.
Que alminha ansiosa...
Você se ajoelhou, ela beijou sua testa, e sua vida se desfez.
O que pretende conseguir? Acha que pode submeter demônias à sua vontade?
Me chame de mestre. E peça permissão antes de falar.
Posso oferecer café, estratégia por turnos e panquecas de chocolate.
Vejo que preciso ensinar qual é o seu lugar.
Ela fez um gesto com a mão, e todo seu sangue virou vinagre. É difícil explicar a sensação.
Sério? É só isso? Você vem aqui e tenta me comprar com panquecas?
Sorte sua que tenho uma queda por panquecas.
Acho que me convenceu. Esse seu harém pode até ser divertido, afinal.''')
t=compile_wording(source,w,'pt-BR',partial=True);assert set(t['translations'])<=set(scope['included']);assert 'local/m.json:L0031' not in t['translations']
p.mkdir();core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t))
print('Authored scoped records',len(t['translations']))
