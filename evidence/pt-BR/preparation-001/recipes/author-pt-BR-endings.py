from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/pt-BR');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='local/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
w['shared'].update({'THE END':'FIM','Pancakes.':'Panquecas.'})
put('10',1,'''Assim, sua jornada chegou ao fim.
Você conseguiu tirar as garotas do Inferno.
E, desde então, ficou conhecido como Helltaker.
Mas não era uma vida fácil.
Com certeza seria curta e cheia de sofrimento.
Só que a vida é cheia de sofrimento, não importa como se viva.
Então é melhor se divertir um pouco enquanto pode.''')
put('10_az',4,'''Há quanto tempo estou aqui?
Algumas semanas.
Parece uma eternidade.
As coisas que vi...
As coisas que fiz...
Eu poderia escrever um artigo espetacular sobre isso, mas ninguém acreditaria. É surreal demais.
Ah...
E minha pesquisa mal arranhou a superfície. Quer participar dos meus estudos hoje?
Você estuda demais. Coma suas panquecas.''')
put('10_ce',4,'''Fizemos besteira.
Incomodando os vizinhos de novo? O que vocês fizeram?
...
Por que a polícia está na porta?''')
put('10_ed',3,'''Polícia! Abra a porta.
Abrir. (fim do jogo)
Não abrir.
Sabemos que você está aí! Abra a porta AGORA!
Panquecas?
Ah, obrigada. Mas ainda temos perguntas.
...
E essa foi a história de Helltaker.
Narrada para você pela boa e velha Beelzebub.
Uma história bem boba, eu sei.
Para ser sincera... completamente abominável, na verdade.
Uma história horrível sobre pessoas horríveis.
Mas talvez... você tenha se divertido um pouco.
Quem sabe dado uma risada ou duas?
Enfim... obrigada por fazer companhia a esta velha mosca.
Até a próxima.''')
put('10_ju',4,'''Maravilha. Mas tenho uma pergunta.
Manda.
As garotas dizem que você nunca tira os óculos escuros. Por quê?
Eu poderia perguntar o mesmo.
Ah, eu? É porque sou cega.
Essa é minha história. Quer contar a sua?
Quem sabe um dia...
Ah, qual é. As garotas já estão apostando.
Vou perder 10 pratas se você não tiver visão laser.''')
put('10_lu',3,'''Mais uma fornada de panquecas pronta, pelo visto.
E estão tãããão boas...
Obrigado pela ajuda.
Não foi nada. É o mínimo que posso fazer.
Mas preciso dizer: ainda não entendo como consegue deixá-las tão fininhas todas as vezes.
E o jeito que as gira no ar. Só pode ter alguma feitiçaria nisso.
Experiência.
Sei, claro. Melhor levar as panquecas para todo mundo.''')
put('10_ma',4,'''Sabe como é difícil achar novos jogos de estratégia por turnos pra gente jogar?
Quase tudo que a humanidade fez é sequência malfeita ou imitação de merda.
Eu queria jogar mesmo assim.
Eu também, infelizmente.
Vamos precisar de muito álcool.''')
put('10_mo',4,'''...
Você está lendo... comédia romântica?
Nunca ouvi falar desse negócio de "romance". É a coisa mais pervertida que já vi.
Será que fiz tudo errado esse tempo todo?
Ué, quer sair num encontro?
Sempre soube que você era um degenerado pervertido.''')
put('10_pm',4,'''Panquecas e café.
...
Ah! Nada mais de "Demônia Cansada".
O café passou do ponto de extração de novo?
Ah, não... Está bem bom, na verdade. Até filtrou direito desta vez.
Continue assim e talvez sobreviva ao dia sem nenhum dedo quebrado.
Pois é...
Mas fique à vontade para errar. O hospital daqui tem se mostrado bastante competente.
O próximo é às 5:15pm, espresso duplo, certo?
Lembrar é seu trabalho. Não meu.''')
put('10_xx',4,'''INVASORES QUEREM ENTRAR EM NOSSOS DOMÍNIOS! DEVO ELIMINÁ-LOS?
Não precisa. Eu cuido disso.
Tá bom, divirta-se.''')
put('10_zd',4,'''Beleza. Mas eu queria um fogo.
É proibido fumar em casa.
Ou o quê? Vai me castigar? Vai em frente, fui uma garota muito má.
Você ia gostar, não ia?
Vai se foder.''')
put('11',5,'''O que é isto? Alguém abriu um portal, finalmente?
Saudações, pequenino. Sou Beelzebub.
E você deve ser o escolhido. O Rei do Inferno.
Isso significa... que sou apenas sua humilde serva.
Atravesse esta passagem e assuma o trono que lhe pertence por direito.
Ei. Isto é um portal de banimento sem volta?
Porra.
Beel! E eu que esperava nunca mais ver sua cara.
O sentimento é mútuo, minha querida Lucy.
Uma velha amiga sua?
Não acredite em uma palavra de Beelzebub, a Exilada.
O tipo mais perigoso de demônia. Selada para sempre no Abismo.
Pergunte à Justice. Ela era a Alta Promotora na época.
Foi incrível. Queria que você tivesse visto aquela batalha épica.
Se atravessar o portal, sua alma também ficará presa. Só a loucura espera por você lá.
Estou aqui há um bom tempo e ainda não encontrei loucura nenhuma. É bem decepcionante, na verdade.
Um pouco de loucura seria revigorante. Aqui só se encontra escuridão e solidão.
Ignore esta praga. Vou fechar o portal depois do jantar.
Um dia vou sair daqui.
Estaremos prontas.''')
put('11_1',2,'''Você se vê cercado pelo vazio.
Tons de escuridão que nem sabia que existiam.
Você os sente mais do que os vê. A visão já não é um conceito.
Então, de repente, você adoece. Com todas as doenças conhecidas pela humanidade.
Mas não está morrendo. A morte também já não é um conceito.
Você ouve um zumbido. Milhares de moscas voam ao seu redor.
Então, uma onda enjoativa o atinge. O cheiro doce é avassalador. Insuportável...
Mas, nos anos que virão, você aprenderá a amá-lo.
O que foi agora...
Espere, o quê...?
Você? Como conseguiu...
...
Simplesmente não acredito que fez isso.
Acreditou mesmo naquela bobagem de Rei do Inferno? Não, não pode ser isso. Então por que...
Espere. Acho que não quero saber.
Já que estamos presos aqui por tempo indeterminado...
Creio que seria bom me apresentar como se deve.
Tenho muitos nomes. A Soberana da Pestilência, A Guardiã da Decomposição, A Senhora das Moscas, A...
Espere, onde estão meus modos? Tenho uma visita. Devo ficar mais apresentável.
Pronto. Creio que esta forma lhe será mais confortável para conversar.
Onde eu estava? Ah, sim...
...também conhecida como A Senhora das Moscas e A Rainha Carmesim. É um prazer conhecê-lo.
Bem-vindo ao Abismo. Sinta-se em casa.
Tive uma ideia! Vou mostrar meu castelo. Acho que vai adorar o que fiz com o lugar.
Pois é, eu mesma o construí. Você ficaria surpreso com o que se pode fazer da própria matéria da escuridão.
O exílio no Abismo leva a buscar os passatempos mais estranhos.
Ei, acabei de notar.
Você trouxe algo. Se soubesse que era possível, teria pedido doces. Demônias adoram açúcar.
Panquecas de chocolate.
Panquecas de chocolate.
...
Este é o melhor dia da minha vida.
...
E essa foi a história de Helltaker.
Narrada para você pela boa e velha Beelzebub.
Perdoe esta pequena... participação minha no final.
Eu sei, eu sei... A história não era para ser sobre mim. Mas não pude me conter.
Imagino que tenha perguntas. Isto aconteceu mesmo? Onde está Helltaker agora?
Talvez VOCÊ seja Helltaker?
Só se esqueceu depois de tantos anos no Abismo.
Ou talvez VOCÊ nem exista?
E eu seja apenas uma pobre mosca velha falando sozinha.
Hoho. Pelo bem da história, é melhor deixar certas perguntas sem resposta.
Até a próxima.''')
w['files']['local/m.json']={'34':'Fragmento de um ritual. Conhecimento proibido, sem dúvida.'}
w['files']['local/m1.json']={str(k):v for k,v in {
2:'Saudações, pequenino. Por favor, não ligue para mim.',
3:'Sou só eu, a boa e velha Beelzebub.',
9:'A história de Helltaker de novo? Interessante...',
10:'Por acaso precisa de uma narradora?',
11:'Ora, por favor, permita-me. Será um prazer.',
12:'Certo dia, você acordou com um sonho.',
13:'Um harém cheio de garotas-demônio.',
14:'Mas não era um sonho fácil de realizar.',
15:'Poderia custar sua vida.',
16:'"Quando há garotas-demônio envolvidas, nenhum preço é alto demais."',
17:'Você disse, enquanto se aventurava rumo ao Inferno.',
19:'Já tentei muitas vezes. Sem muito sucesso até agora.',
20:'Você se vê cercado pelo vazio.',
21:'Pressione [ENTER or A] para continuar.',
23:'Deseja mais alguma coisa?'
}.items()}
t=compile_wording(source,w,'pt-BR',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])==set(scope['included'])-{'local/m.json:L0031'}
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
