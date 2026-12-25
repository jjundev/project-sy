import json,sys
from pathlib import Path
W=Path(__file__).parent
sys.path.insert(0,str(W.resolve()))
from extract_layout import extract
SKILL=Path('.agents/skills/english-reading-html').resolve()
sys.path.insert(0,str(SKILL/'scripts'))
from validate_content import validate
from render_html import render
source,_=extract((W/'pdf_path.txt').read_text())
lesson=json.loads(json.dumps(source))
lesson['meta']={'title':'의미 단위로 끊어 읽기 · 공통영어2 NE능률 Lesson 3','course':'공통영어2 · NE능률(민병천)','scope':'Lesson 3 · A Timeless Symbol of Korea · 본문 1–5 (38문장)','source_title':'공통영어2 NE능률(민병천) Lesson 3 내용정리 플러스','recap_expression':'make a deal with / date back to / have a place'}
# Each entry: source-preserving phrases, generated phrase meanings, vocabulary, grammar.
D=[
('Tae Keller의 책과 한국 설화','Tae Keller는 할머니에게 들은 설화에서 영감을 받아 책을 썼고, 호랑이에 대한 대중의 관심을 되살리고자 했습니다.',[
('Children around the world|learned a bit more about Korean culture|when writer Tae Keller published her book When You Trap a Tiger in 2020.', '전 세계 아이들은|한국 문화에 대해 조금 더 알게 되었다|작가 Tae Keller가 2020년에 자신의 책 When You Trap a Tiger를 출판했을 때', 'publish~출판하다~책을 세상에 내놓는다는 뜻이에요.;a bit~조금~비교급 more의 정도를 덧붙여요.', 'Children이 주어, learned가 동사예요. when 뒤의 절은 언제 한국 문화에 대해 알게 되었는지 설명해요.'),
('Its story|starts with a girl|who meets a tiger.', '그 책의 이야기는|한 소녀로부터 시작된다|호랑이를 만나는', 'start with~으로 시작하다~이야기의 출발점을 나타내요.', 'Its는 앞 문장의 책을 가리켜요. who meets a tiger는 a girl을 꾸미는 관계절이에요.'),
('Her grandmother|knows the tiger|as well.', '그 소녀의 할머니는|그 호랑이를 알고 있다|역시', 'as well~또한, 역시~문장 끝에서 too처럼 쓰여요.', 'Her는 소녀를 가리켜요. as well은 할머니도 호랑이를 안다는 사실을 덧붙여요.'),
('When her grandmother gets sick,|the girl|makes a deal with the tiger.', '그 소녀의 할머니가 아프게 되자|그 소녀는|그 호랑이와 거래를 한다', 'get sick~아프게 되다~get 뒤의 형용사는 변화한 상태를 나타내요.;make a deal with~와 거래하다~deal은 여기서 거래나 합의라는 뜻이에요.', 'When절은 사건이 일어나는 때를 나타내요. gets sick의 get은 상태 변화를, makes a deal은 거래하는 행동을 나타내요.'),
('Keller’s inspiration for her award-winning book|was an old folktale|that her halmoni (grandmother) used to tell her.', 'Keller가 수상 도서를 쓰는 데 받은 영감은|옛 설화였다|그녀의 할머니가 그녀에게 이야기해 주곤 했던', 'inspiration~영감~창작을 하게 만든 생각이나 자극이에요.;used to~하곤 했다~과거의 습관을 말하며 뒤에 동사원형이 와요.', '주어의 중심은 inspiration, 동사는 was예요. that절은 an old folktale을 꾸미며, tell의 이야기 내용에 해당하는 목적어가 관계대명사로 연결되어 있어요.'),
('It is called “The Sun and the Moon,”|and it is about a brother, a sister, and a tiger.', '그 설화는 ‘해님 달님’이라고 불린다|그리고 오빠와 여동생, 호랑이에 관한 이야기이다', 'be called~라고 불리다~이름을 말하는 수동 표현이에요.', 'It은 앞 문장의 옛 설화를 가리켜요. is called는 수동태이고, about 뒤의 세 명사는 and로 연결되어 있어요.'),
('Keller wanted to revive the public’s interest in tigers|by writing her own book.', 'Keller는 호랑이에 대한 대중의 관심을 되살리고 싶어 했다|자신의 책을 씀으로써', 'revive~되살리다~약해진 관심을 다시 일으킨다는 뜻이에요.;by -ing~함으로써~어떤 일을 하는 방법을 나타내요.', 'wanted 뒤의 to revive는 무엇을 원했는지 설명해요. by writing은 그 목적을 이루는 방법을 나타내요.')]),
('한국 문화에 나타난 호랑이','호랑이는 오래전부터 한국에 살았으며, 바위 그림과 설화 등 문화의 여러 영역에 등장했습니다.',[
('How|is the tiger related to Korean culture?', '어떻게|호랑이는 한국 문화와 관련되어 있는가', 'be related to~와 관련이 있다~두 대상 사이의 관계를 나타내요.', 'How로 관계의 방식을 물어요. 의문문이므로 is가 주어 the tiger보다 앞에 있어요.'),
('Long ago,|tigers were so abundant in Korea|that people often called the country the “Land of Tigers.”', '오래전|한국에는 호랑이가 매우 많았다|그래서 사람들은 종종 그 나라를 ‘호랑이의 땅’이라고 불렀다', 'abundant~풍부한, 많은~호랑이의 수가 많았다는 뜻이에요.;call A B~A를 B라고 부르다~나라를 특정한 이름으로 불렀어요.', 'so abundant that은 ‘매우 많아서 …하다’라는 정도와 결과를 연결해요. called 뒤에서 the country가 목적어, the “Land of Tigers”가 목적격보어예요.'),
('It is estimated|that tigers lived in Korea|for at least 100,000 years.', '추정된다|호랑이가 한국에 살았다고|적어도 십만 년 동안', 'estimate~추정하다~확인한 단서를 바탕으로 어림잡는다는 뜻이에요.;at least~적어도~최소한의 수량이나 기간을 나타내요.', 'It은 가주어이고 that절이 실제 추정 내용이에요. is estimated는 ‘추정된다’라는 수동태예요.'),
('The first appearance of a tiger in Korean culture|dates back to the rock art of the Bronze Age.', '한국 문화에서 호랑이의 첫 등장은|청동기 시대의 바위 그림까지 거슬러 올라간다', 'date back to~까지 거슬러 올라가다~기원이나 시작 시점을 말해요.;Bronze Age~청동기 시대~청동기를 사용하던 시대예요.', '주어의 중심은 단수 명사 appearance이므로 dates가 쓰였어요. of a tiger와 in Korean culture는 어떤 등장인지 구체화해요.'),
('It depicts people|hunting various animals,|including tigers.', '그 바위 그림은 사람들을 묘사한다|다양한 동물을 사냥하는|호랑이를 포함하여', 'depict~묘사하다~그림으로 어떤 모습을 보여 준다는 뜻이에요.;including~을 포함하여~여러 동물 중 호랑이도 들어간다는 말이에요.', 'It은 앞 문장의 바위 그림을 가리켜요. hunting various animals는 people의 행동을 설명하는 현재분사구예요.'),
('Since then,|tigers have appeared in many aspects of Korean culture,|from legends to art and musical instruments.', '그때부터|호랑이는 한국 문화의 많은 측면에 등장해 왔다|전설에서부터 미술과 악기에 이르기까지', 'aspect~측면, 영역~문화의 여러 부분을 가리켜요.;from A to B~A에서 B까지~다양한 영역의 범위를 보여 줘요.', 'Since then과 have appeared가 과거부터 현재까지 이어진 등장을 나타내요. from 뒤의 legends와 to 뒤의 art and musical instruments를 연결해 읽어요.'),
('Some of you|may have heard Korean folktales|featuring tigers.', '여러분 중 일부는|한국 설화를 들어 봤을지도 모른다|호랑이가 등장하는', 'folktale~설화, 민간 이야기~사람들 사이에서 전해 내려오는 이야기예요.;feature~등장시키다~이야기에서 호랑이를 다룬다는 뜻이에요.', 'may have heard는 과거에 들어 본 경험에 대한 추측이에요. featuring tigers는 Korean folktales를 꾸미는 현재분사구예요.'),
('In fact,|approximately forty percent of Korean folktales about animals|include a tiger.', '사실|동물에 관한 한국 설화의 약 40퍼센트는|호랑이를 포함한다', 'approximately~대략, 약~정확한 수치가 아닌 어림값임을 나타내요.;include~포함하다~설화에 호랑이가 등장한다는 말이에요.', '주어는 approximately부터 animals까지예요. percent of 뒤의 복수 명사 folktales에 맞춰 복수 동사 include를 썼어요.'),
('Tigers in Korean folktales|are sometimes shown in a positive light|and sometimes as foolish creatures.', '한국 설화 속 호랑이는|때로는 긍정적인 시각으로 그려진다|그리고 때로는 어리석은 존재로 그려진다', 'in a positive light~긍정적인 시각으로~어떤 대상을 좋게 바라보는 관점을 나타내요.;foolish~어리석은~판단이 현명하지 못하다는 뜻이에요.', 'are shown은 ‘보여진다, 그려진다’라는 수동태예요. 두 sometimes가 호랑이의 서로 다른 두 모습을 대조해요.'),
('For example, in one story,|a tiger helps a human become rich|after the human saves the tiger’s life.', '예를 들어 한 이야기에서는|호랑이가 한 사람이 부자가 되도록 돕는다|그 사람이 호랑이의 생명을 구해 준 후에', 'help A become B~A가 B가 되도록 돕다~help 뒤에서 become이 목적어의 행동을 설명해요.;save a life~생명을 구하다~목숨을 잃지 않게 도와준다는 뜻이에요.', 'helps 뒤의 a human이 목적어, become rich가 목적격보어예요. after절은 호랑이가 돕기 전에 일어난 사건을 설명해요.')]),
('두려움과 존경에서 국가의 상징으로','설화 속 호랑이는 사람들의 존경과 두려움을 반영합니다. 개체 수 감소로 약해졌던 상징성은 올림픽 마스코트를 통해 되살아났습니다.',[
('In another story,|a tiger hears a mother tell her crying baby,|“Don’t cry. Here’s a gotgam.”', '또 다른 이야기에서는|호랑이가 한 어머니가 우는 아기에게 말하는 것을 듣는다|‘울지 마. 여기 곶감이 있단다.’라고', 'hear A do~A가 하는 것을 듣다~hear 뒤의 동사원형 tell에 주목해요.;crying~울고 있는~바로 뒤의 baby를 꾸며요.', 'hears의 목적어는 a mother이고 tell이 목적격보어예요. Don’t cry는 부정 명령문이며 Here’s는 Here is를 줄인 말이에요.'),
('Because the baby stops crying,|the tiger mistakenly thinks|the gotgam is a very scary creature|and runs away.', '아기가 울음을 멈추기 때문에|호랑이는 잘못 생각한다|곶감이 매우 무서운 생명체라고|그리고 달아난다', 'stop -ing~하던 일을 멈추다~crying을 목적어로 받아 울음을 그친다는 뜻이에요.;run away~달아나다~호랑이가 무서워 도망치는 행동이에요.', 'Because절은 호랑이가 오해하는 이유예요. thinks 뒤에는 생각의 내용을 나타내는 that이 생략되어 있고, thinks와 runs가 같은 주어를 공유해요.'),
('It seems|that people at the time had conflicting feelings about tigers.', '처럼 보인다|당시 사람들이 호랑이에 대해 상충되는 감정을 지녔던 것', 'conflicting~상충되는~서로 반대되어 함께 어울리기 어려운 감정을 말해요.;at the time~그 당시에~앞에서 다루는 과거 시점을 뜻해요.', 'It seems that은 ‘…인 것 같다’라는 표현이에요. seems는 현재의 판단이고 had는 과거 사람들이 지녔던 감정을 말해요.'),
('They|had respect for tigers’ power and courage.', '그들은|호랑이의 힘과 용기에 대해 존경심을 지녔다', 'respect~존경심~여기서는 동사가 아닌 명사예요.;courage~용기~두려움에 맞서는 힘을 뜻해요.', 'They는 당시 사람들을 가리켜요. for 뒤에서 power와 courage가 and로 연결되어 존경의 대상을 설명해요.'),
('However, they were also scared of tigers|because being injured or even killed by tigers|was common in the past.', '그러나 그들은 호랑이를 무서워하기도 했다|호랑이에게 다치거나 심지어 죽임을 당하는 것이|과거에는 흔했기 때문에', 'be scared of~을 무서워하다~두려움의 대상을 of 뒤에 써요.;injure~다치게 하다~being injured는 다치는 일을 뜻해요.', 'because절의 주어는 being injured or even killed by tigers라는 동명사구예요. killed 앞에는 being이 공통으로 걸리며, 그 일을 하나로 보아 was를 썼어요.'),
('They may have made tigers into foolish characters|in order to be less scared of them.', '그들은 호랑이를 어리석은 캐릭터로 만들었을지도 모른다|호랑이를 덜 무서워하기 위해', 'make A into B~A를 B로 만들다~이야기 속에서 어떤 모습으로 표현했는지를 말해요.;in order to~하기 위해~행동의 목적을 나타내요.', 'may have made는 과거 행동에 대한 추측이에요. less는 scared의 정도를 낮추고, them은 tigers를 가리켜요.'),
('Tigers in Korea faced a decline in population|due to hunting during the Joseon period|and nearly went extinct during the Japanese colonial era.', '한국의 호랑이는 개체 수 감소에 직면했다|조선 시대의 사냥 때문에|그리고 일제 강점기에 거의 멸종에 이르렀다', 'decline~감소~여기서는 개체 수가 줄어드는 현상을 뜻해요.;go extinct~멸종되다~go 뒤의 형용사는 변화한 상태를 나타내요.', '주어 Tigers에 faced와 went가 and로 연결되어 있어요. due to 뒤에는 원인인 hunting이, during 뒤에는 각 시대가 와요.'),
('With the disappearance of tigers in Korea,|their use as a symbol of the nation|faded away.', '한국에서 호랑이가 사라짐에 따라|국가의 상징으로서 호랑이가 쓰이는 일도|점차 희미해졌다', 'disappearance~사라짐~호랑이가 자취를 감추는 일을 뜻해요.;fade away~점차 사라지다~상징으로 쓰이는 일이 약해졌다는 뜻이에요.', 'With로 시작하는 전치사구는 변화를 둘러싼 상황을 제시해요. 주어는 their use이고 as a symbol of the nation이 어떤 용도인지 설명해요.'),
('However, their symbolism was revived in modern times|through their selection as the mascot|for both Olympics hosted by Korea.', '그러나 호랑이의 상징성은 현대에 되살아났다|마스코트로 선정됨으로써|한국에서 개최된 두 올림픽의', 'symbolism~상징성~호랑이가 국가를 대표하는 의미를 말해요.;selection~선정~마스코트로 뽑힌 일을 명사로 표현했어요.', 'was revived는 ‘되살아났다’라는 수동태예요. hosted by Korea는 both Olympics를 뒤에서 꾸미는 과거분사구예요.'),
('Hodori was the mascot|for the Seoul Summer Olympics in 1988.', '호돌이는 마스코트였다|1988년 서울 하계 올림픽의', 'mascot~마스코트~행사를 대표하는 상징 캐릭터예요.;Summer Olympics~하계 올림픽~여름철 종목을 중심으로 열리는 올림픽이에요.', 'Hodori가 주어, was가 동사, the mascot이 주격보어예요. for 뒤의 표현은 어느 행사의 마스코트인지 알려 줘요.'),
('It was a Siberian tiger,|which represents courage.', '그것은 시베리안 호랑이였다|그리고 시베리안 호랑이는 용기를 상징한다', 'represent~상징하다~어떤 의미를 나타내는지 말해요.;Siberian tiger~시베리안 호랑이~호돌이가 어떤 호랑이를 바탕으로 했는지 알려 줘요.', '쉼표 뒤의 which절은 a Siberian tiger에 설명을 덧붙여요. 제공 해석에는 ‘그들은’이라고 되어 있지만 영어 관계절의 주어는 단수 which이며, 제공 해석은 원문 그대로 보존했어요.'),
('The PyeongChang Winter Olympics in 2018|created Soohorang, a white tiger,|as its mascot.', '2018년 평창 동계 올림픽은|백호인 수호랑을 만들었다|자신의 마스코트로', 'white tiger~백호~흰색 털을 가진 호랑이예요.;as~으로~수호랑에게 부여한 역할을 나타내요.', 'Soohorang과 a white tiger는 같은 대상을 가리키는 동격 관계예요. its는 평창 동계 올림픽을 가리켜요.'),
('White tigers|are considered sacred guardians.', '백호는|신성한 수호자로 여겨진다', 'sacred~신성한~특별히 거룩하고 소중하게 여겨진다는 뜻이에요.;guardian~수호자~지켜 주는 존재를 가리켜요.', 'consider A B는 ‘A를 B로 여기다’라는 구조예요. 여기서는 White tigers를 주어로 한 수동태 are considered가 쓰였어요.')]),
('세계가 주목한 범 내려온다','전통 가곡 수궁가를 재해석한 노래 범 내려온다는 전 세계의 관심을 모았습니다.',[
('Tigers are also mentioned|in the K-pop song “Tiger is Coming.”', '호랑이는 또한 언급된다|한국 대중가요 ‘범 내려온다’에서', 'mention~언급하다~대화나 노래에서 어떤 대상을 말한다는 뜻이에요.', 'are mentioned는 호랑이가 언급되는 대상임을 보여 주는 수동태예요. 노래 제목 안의 is Coming은 현재진행형이에요.'),
('One verse of the song|is a reinterpreted version of “Sugungga,”|which is a traditional Korean song.', '그 노래의 한 구절은|‘수궁가’를 재해석한 버전이다|그리고 수궁가는 한국의 전통 가곡이다', 'verse~노래의 한 구절~여기서는 노래 가사의 일부를 뜻해요.;reinterpret~재해석하다~기존 작품을 새롭게 해석한다는 뜻이에요.', '주어의 중심은 단수 명사 verse여서 is를 썼어요. reinterpreted는 version을 꾸미고, which절은 Sugungga에 설명을 덧붙여요.'),
('The song drew worldwide attention,|and its video was viewed millions of times online.', '그 노래는 세계적인 관심을 끌었다|그리고 그 영상은 온라인에서 수백만 회 시청되었다', 'draw attention~관심을 끌다~drew는 draw의 과거형이에요.;millions of~수백만의~정확한 수 대신 매우 큰 수를 나타내요.', 'and가 두 절을 연결해요. 앞 절은 능동태 drew, 뒤 절은 수동태 was viewed이며 its는 그 노래를 가리켜요.')]),
('오늘날에도 이어지는 호랑이의 의미','야생 호랑이의 수는 적지만, 호랑이는 이야기와 문화 속에서 한국의 상징으로 계속 자리하고 있습니다.',[
('These days,|only a few wild tigers|have been reported to be living in North Korea.', '오늘날|단지 소수의 야생 호랑이만이|북한에 살고 있다고 보고되어 왔다', 'a few~소수의, 몇몇의~복수 명사와 함께 쓰여 적지만 존재함을 나타내요.;wild~야생의~사람이 기르지 않는 상태를 말해요.', 'have been reported는 현재완료 수동태예요. to be living은 보고된 내용 속에서 살아가는 상태가 진행 중임을 나타내요.'),
('However, the history, stories, and cultural meaning of tigers|still have a place|among modern Korean people.', '그러나 호랑이의 역사와 이야기, 문화적 의미는|여전히 자리를 차지하고 있다|현대 한국 사람들 사이에서', 'have a place~자리를 차지하다~여기서는 문화적 의미가 여전히 남아 있다는 뜻이에요.;among~사이에서~여러 사람들 속에 존재함을 나타내요.', 'history, stories, and cultural meaning이 and로 연결된 주어예요. 복수로 취급하므로 동사는 have이며 still이 지속을 강조해요.'),
('Who can deny|that the tiger is a symbol of Korea?', '누가 부정할 수 있을까|호랑이가 한국의 상징이라는 것을', 'deny~부정하다~어떤 사실을 인정하지 않는다는 뜻이에요.;symbol~상징~어떤 나라나 생각을 대표하는 존재예요.', 'Who가 주어이므로 별도의 주어와 동사 자리 바꿈이 없어요. that절은 deny의 목적어이며, 이 질문은 사실상 누구도 부정할 수 없다는 뜻을 강조해요.'),
('In 2021,|the National Folk Museum of Korea published a book|that collects all the stories about tigers in Korea.', '2021년에|국립 민속 박물관은 책을 출판했다|한국의 호랑이에 관한 모든 이야기를 모은', 'collect~모으다~여러 이야기를 한곳에 모았다는 뜻이에요.;folk~민속의~전통 생활과 문화를 나타내는 말이에요.', 'that절은 앞의 a book을 꾸미는 관계절이에요. that이 관계절 안에서 주어 역할을 하고 단수 선행사 a book에 맞춰 collects를 썼어요.'),
('How about looking for tigers|around you now?', '호랑이를 찾아보는 것은 어떨까|이제 여러분 주변에서', 'How about -ing?~하는 것은 어떨까?~상대에게 행동을 제안하는 표현이에요.;look for~찾다~주변에서 호랑이의 흔적이나 상징을 찾아보자는 말이에요.', 'How about 뒤에는 동명사 looking이 와요. around you는 장소, now는 시간을 덧붙여요.')])]
for c,(title,summary,entries) in zip(lesson['chapters'],D):
 c.update(title=title,summary=summary)
 assert len(c['sentences'])==len(entries)
 for s,(words,meanings,vs,note) in zip(c['sentences'],entries):
  ws,ms=words.split('|'),meanings.split('|');assert len(ws)==len(ms)
  assert ' '.join(ws)==s['en'],(c['id'],s['no'],' '.join(ws),s['en'])
  s['chunks']=[{'word':w,'meaning':m} for w,m in zip(ws,ms)]
  s['vocab']=[dict(zip(['term','meaning','detail'],v.split('~'))) for v in vs.split(';')]
  s['note']=note
fresh,_=extract((W/'pdf_path.txt').read_text())
print(validate(lesson,fresh))
(W/'lesson.json').write_text(json.dumps(lesson,ensure_ascii=False,indent=2))
out=Path('output')/(Path((W/'pdf_path.txt').read_text()).stem+'_학습.html')
assert not out.exists(),'Output already exists'
out.write_text(render(lesson,fresh))
(W/'html_path.txt').write_text(str(out.resolve()))
print(out)
