from pathlib import Path
from helltaker_localization import core
from tools.build_dialogue_scope import load_scope
from tools.compile_translation import compile_wording
source,scope=load_scope();p=Path('translations/pt-BR');w=core.read_json(p/'wording.json');old=core.read_json(p/'translation.json')
def put(file,start,text):
 key='localHM/'+file+'.json';assert key not in w['files'];w['files'][key]={str(start+i):v for i,v in enumerate(text.splitlines())}
put('hm_0',1,'''Prefere começar do início?
Ou devo passar às partes mais adiante da história?
Começa como a maioria das histórias.
Certo dia, o protagonista acorda de um sonho.
Mas é um pesadelo febril.
Seu corpo e sua mente já não lhe pertencem.''')
put('hm_1',4,'''Mais um acordou! E que belo espécime.
Foi você que fez isso comigo? Explique-se agora!
Estou tentando criar uma fusão perfeita de humano e demônio.
Vamos submeter esse corpo delicioso ao próximo desafio?
Inicie a fase 2, Lucy.
Como desejar, Loremaster.''')
put('hm_2',4,'''A mortalidade no próximo teste é brutal. Mas não se preocupe, tenho grandes esperanças em você.
Chega disso! Me solte ou vou mostrar o que é sofrimento DE VERDADE!
Segundo os dados, você é a Cobaia 66 do lote experimental 6. Muito promissor.
Três seis. Sim. Há poder nesses números. Se alguém pode passar no meu exame, é você.
Permissão para falar, Loremaster?
Sim, Lucy? O que foi?
A Cobaia 66 morreu ontem. Esta é a Cobaia 67.
Ora, obrigada por destruir minhas esperanças.''')
put('hm_3',4,'''Ainda vivo, Cobaia não-66?
Vou te pegar, e se acha que seus brinquedos vão me impedir, está muito enganada!
Claro, tanto faz. Como suas chances de sobreviver são astronomicamente baixas, posso contar um segredo...
Veja bem, não sou uma demônia de verdade. Na verdade, sou um anjo.
Meu projeto de pesquisa exigiu que eu me disfarçasse de demônia e chegasse ao topo da hierarquia do Inferno.
Você ficaria surpreso com a facilidade de tomar o Inferno.
Subestimaram minha curiosidade. Não é, Lucy?
...''')
put('hm_4',3,'''Cometi inúmeras atrocidades, é verdade. Mas foi tudo em nome da ciência.
Para que todo pecado seja analisado, documentado e arquivado... Quem sabe até curado, um dia...
É isso que diferencia anjos de demônios. A motivação por trás das ações.
Continue falando sozinha, monstro. Logo minhas mãos estarão no seu pescoço.
Você não acredita que sou um anjo, não é?
Eu mostraria minha auréola... Se soubesse onde a coloquei.
Espere um pouco... Será que eu não-
Não, não, não! É impossível. Devo ter deixado no outro jaleco.
O próximo teste é particularmente sádico. Divirta-se.''')
put('hm_5',4,'''Que eu seja condenada! Você manda bem para um número que não é 66. Até agora, seu desempenho merece A+.
Você sabe que eu sempre posso pular os quebra-cabeças pelo menu, né?
Quase me sinto jovem de novo. Uma estudante angelical ingênua escrevendo uma tese sobre Pecado Moderno.
Claro que, a esta altura, já pesquisei exaustivamente todos os pecados da história registrada. Dez vezes.
Mas basta ver algo levemente sugestivo para ela suar como uma adolescente no cio.
Lucy, por favor. Eu disse para pedir permissão antes de zombar de mim.''')
put('hm_6',3,'''Santo céu, não acredito. Você chegou mesmo à fase final. Nenhuma outra cobaia foi tão longe.
Temos tortas de maçã. Gosta de tortas de maçã? Passe no último teste e pode ficar com todas!
Quer alguma outra recompensa? É só dizer, e será sua!
Vou tirar de você tudo que lhe é precioso. Acho que vou começar por essa sua empregadinha demônia metida.
Ah! Vejo que você sabe o que é bom na vida!
Posso confirmar que não há ninguém melhor que a Lucy.
Ela é inteligente, dedicada e só tenta me assassinar duas vezes por semana.
E nem me faça começar a falar da qualidade das panquecas dela.
Mas receio que não possa ficar com ela. Eu jamais abriria mão da minha melhor garota.''')
put('hm_7',5,'''Você passou.
Finalmente conseguimos.
Conseguimos cometer um pecado contra a própria criação.
Fantástico. Agora pode passar para a parte de entregar as tortas de maçã?
Aquelas tortas de maçã que prometi? Nós nos empolgamos um pouco e já comemos todas.
E quando digo "nós", quero dizer Lucy.
...
Vai ter que esperar nossa cientista-chefe de tortas de maçã fazer mais.
A torta de maçã está pronta!
Falando no diabo. Justice é uma bênção que não para de nos agraciar.
Não poderia ter dito melhor.
Ah, que é isso, gente.
Espero que se engasguem, suas bruxas malucas!
Aqui está sua torta de maçã. Você mereceu.
Lucy, seja uma querida e traga café para nós também.
Cobaia 67, você é o primeiro exemplar saudável e estável de uma nova espécie de demônio.
Você não faz ideia do quanto podemos aprender com você.
E eu quero aprender TUDO.''')
put('hm_8',4,'''Pronto.
Agora sim, parece um belo demônio de verdade.
Acha minha humilhação divertida, sua diabinha miserável?
Ah, qual é. Ficou bem em você. De verdade.
Também não é como se pudesse escolher o que vestir. Agora é propriedade do nosso "anjinho".
Assim como todo o Inferno, aliás. É uma maldita vergonha.
Um dia vou recuperar minha coroa. Guarde minhas palavras.
Mas fico pensando. Quando chegar a hora... Vai ficar do meu lado ou do dela?
...
Ela me conhece bem. Mas não conhece você.
Você pode ser imprevisível e, portanto, útil.
Pense no que eu disse, está bem?
Você me lembra um homem que conheci.
Como será que ele anda hoje em dia?''')
t=compile_wording(source,w,'pt-BR',partial=True)
assert all(t['translations'][k]==v for k,v in old['translations'].items());assert set(t['translations'])<=set(scope['included'])
core.atomic_write(p/'wording.json',core.json_bytes(w));core.atomic_write(p/'translation.json',core.json_bytes(t));print(len(t['translations']))
