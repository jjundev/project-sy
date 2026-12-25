#!/usr/bin/env python3
"""
scripts/build_english_teacher_guide.py
2026 올림포스 전국연합 학력평가 기출 고1 (03강~06강, 8개 지문 61문장)
교사용 심층 독해 & 구문 분석 강의교재 PDF 빌더
"""

import json
import os
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PDF_FILENAME = "2026_올림포스_고1_영어해석_강의자료_교사용.pdf"
HTML_FILENAME = "english_teacher_guide.html"
OUTPUT_PDF_PATH = OUTPUT_DIR / PDF_FILENAME
OUTPUT_HTML_PATH = BASE_DIR / "template" / HTML_FILENAME

# All 8 passages dataset
PASSAGES = [
    {
        "unit": "03강 04번",
        "theme": "영재 자녀에 대한 과도한 자랑과 그 위험성 (The Pitfall of Boasting About Gifted Children)",
        "summary": "자녀가 뛰어나다고 해서 주변에 지나치게 자랑하는 것은 아이에게 부응하기 힘든 부담감과 거짓 자아상을 심어주어 역효과를 낳는다.",
        "logic_flow": [
            {"step": "도입 (1~3문장)", "desc": "영재를 둔 부모의 당연한 자랑 심리와 그로 인한 자녀의 스트레스"},
            {"step": "전개 (4~6문장)", "desc": "자랑 행동을 극히 제한해야 하는 이유: 감당 못 할 기대감과 왜곡된 자의식 형성"},
            {"step": "결론 (7~8문장)", "desc": "있는 그대로의 자아를 인정해야 하며, 그렇지 않으면 완벽주의나 낙오로 이어짐"}
        ],
        "key_grammar": [
            "가주어-진주어 구문 (It is very easy to talk..., It is extremely important to limit...)",
            "이어동사의 목적어 위치 (show them off: 대명사는 반드시 중간 위치)",
            "동사 병렬 구조 및 전치사구 수식 (creates expectations that... and also creates...)",
            "5형식 want + O + to-V 및 관계대명사절 (want your child to be who they are)"
        ],
        "sentences": [
            {
                "no": 1,
                "en_chunked": "As the parent of a gifted child, / you need to be aware of / a certain common parent trap.",
                "syntax_desc": "(As the parent of a gifted child) [전치사구 부사구 M] / you [주어 S] / need to be aware of [동사구 V] / a certain common parent trap [목적어 O].",
                "ko_chunked": "영재의 부모로서, / 당신은 주의할 필요가 있다 / 어떤 흔한 부모의 덫을.",
                "ko_full": "영재의 부모로서, 당신은 어떤 흔한 부모의 덫을 주의할 필요가 있다.",
                "vocab": [
                    {"w": "gifted", "m": "영재의, 타고난 재능이 있는", "note": "talent / endowed"},
                    {"w": "be aware of", "m": "~을 주의하다, 인식하다", "note": "= be conscious of"},
                    {"w": "trap", "m": "덫, 함정", "note": "pitfall / snare"}
                ],
                "teaching_points": [
                    {"tag": "주제 암시", "text": "첫 문장에서 'parent trap(부모의 덫)'이라는 핵심 화두를 던지며 문제 제기. 학생들에게 이 덫이 구체적으로 무엇일지 다음 문장을 읽으며 추론하도록 발문."},
                    {"tag": "어법", "text": "need to be aware of: 당위 표현(need to-V)으로 필자의 핵심 논조가 서두부터 직설적으로 드러남."}
                ]
            },
            {
                "no": 2,
                "en_chunked": "Of course you are a proud parent, / and you should be.",
                "syntax_desc": "(Of course) [부사 M] / you [S] / are [V] / a proud parent [보어 C], / and you [S] / should be [V] (proud) [생략].",
                "ko_chunked": "물론 당신은 자랑스러워하는 부모이고, / 그리고 그래야 마땅하다.",
                "ko_full": "물론, 당신은 자랑스러워하는 부모이고, 그리고 그래야 한다.",
                "vocab": [
                    {"w": "proud", "m": "자랑스러워하는, 자부심을 가진", "note": "명사 pride"},
                    {"w": "of course", "m": "물론, 당연히", "note": "상대방 심리에 대한 공감"}
                ],
                "teaching_points": [
                    {"tag": "구문 생략", "text": "should be 뒤에 앞 절의 'a proud parent' (또는 형용사 'proud')가 반복을 피하기 위해 생략됨."},
                    {"tag": "글의 흐름", "text": "부모의 자랑하고 싶은 마음을 먼저 인정(양보/공감)해 줌으로써 다음 문장에서 이어질 반전(While)의 설득력을 높임."}
                ]
            },
            {
                "no": 3,
                "en_chunked": "While it is very easy / to talk nonstop / about your little genius / and his or her remarkable behavior, / this can be very stressful / on your child.",
                "syntax_desc": "<While it [가S] is [V] very easy [C] to talk nonstop [진S] (about your little genius and his or her remarkable behavior) [M]>, / this [S] / can be [V] / very stressful [C] / (on your child) [M].",
                "ko_chunked": "비록 매우 쉽지만 / 쉬지 않고 말하는 것은 / 당신의 작은 천재와 / 그 또는 그녀의 놀라운 행동에 대해, / 이것은 큰 스트레스가 될 수 있다 / 당신의 아이에게.",
                "ko_full": "당신의 작은 천재와 그 또는 그녀의 놀라운 행동에 대해서 쉬지 않고 말하는 것은 매우 쉽지만, 이것은 당신의 아이에게 큰 스트레스가 될 수 있다.",
                "vocab": [
                    {"w": "nonstop", "m": "쉬지 않고, 끊임없이", "note": "부사적 용법"},
                    {"w": "remarkable", "m": "놀라운, 주목할 만한", "note": "= extraordinary, outstanding"},
                    {"w": "stressful", "m": "스트레스가 되는", "note": "아이에게 압박을 줌"}
                ],
                "teaching_points": [
                    {"tag": "가주어-진주어", "text": "While 절 내의 'it'은 가주어, 'to talk nonstop ~'이 진주어. 해석 시 '말하는 것은 쉽지만'으로 바로 연결."},
                    {"tag": "지시대명사 this", "text": "주절의 'this'는 앞 절의 '자녀의 뛰어난 행동에 대해 쉼 없이 자랑하는 것'을 지칭함을 명확히 짚어줄 것."}
                ]
            },
            {
                "no": 4,
                "en_chunked": "It is extremely important / to limit your bragging behavior / to your very close friends, / or your parents.",
                "syntax_desc": "It [가S] is [V] extremely important [C] / to limit your bragging behavior [진S] / (to your very close friends, or your parents) [M].",
                "ko_chunked": "대단히 중요하다 / 당신의 자랑하는 행동을 제한하는 것이 / 당신의 아주 가까운 친구나, / 당신의 부모에게로.",
                "ko_full": "당신의 자랑하는 행동을 당신의 아주 가까운 친구나, 당신의 부모에게로 한정하는 것이 매우 중요하다.",
                "vocab": [
                    {"w": "extremely", "m": "극도로, 대단히", "note": "= immensely, exceedingly"},
                    {"w": "limit A to B", "m": "A를 B로 제한하다/한정하다", "note": "전치사 to 주의"},
                    {"w": "bragging", "m": "자랑하는, 떠벌리는", "note": "동사 brag (자랑하다)"}
                ],
                "teaching_points": [
                    {"tag": "핵심 솔루션", "text": "필자의 실천적 처방(Solution): 아예 자랑하지 말라는 것이 아니라, 범위(to close friends or parents)를 제한하라는 현실적 조언."},
                    {"tag": "어법", "text": "It is ~ to-V (가주어-진주어 구문 재등장). 중요한 문장이므로 영작 서술형 대비 포인트."}
                ]
            },
            {
                "no": 5,
                "en_chunked": "Gifted children feel pressured / when their parents show them off / too much.",
                "syntax_desc": "Gifted children [S] / feel [V] / pressured [C: 과거분사] / <when their parents [S] show off [V] them [O] (too much) [M]>.",
                "ko_chunked": "영재 아이들은 압박감을 느낀다 / 그들의 부모가 그들을 자랑할 때 / 지나치게.",
                "ko_full": "영재는 그들의 부모가 지나치게 그들을 자랑할 때 압박감을 느낀다.",
                "vocab": [
                    {"w": "feel pressured", "m": "압박감을 느끼다", "note": "수동 감정 분사"},
                    {"w": "show off", "m": "자랑하다, 과시하다", "note": "이어동사 (타동사+부사)"}
                ],
                "teaching_points": [
                    {"tag": "이어동사 어순 ★", "text": "'show them off'에서 대명사 목적어(them)는 반드시 타동사와 부사 사이에 와야 함. 'show off them'은 어법상 오답!"},
                    {"tag": "분사 선택", "text": "children이 압박을 주는(pressuring) 것이 아니라 '느끼는' 대상이므로 과거분사 pressured가 쓰임."}
                ]
            },
            {
                "no": 6,
                "en_chunked": "This behavior creates expectations / that they may not be able to live up to, / and also creates a false sense of self / for your child.",
                "syntax_desc": "This behavior [S] / creates [V1] / expectations [O1] / <that they [S] may not be able to live up to [V]> [관계사절] / and (also) creates [V2] / a false sense of self [O2] / (for your child) [M].",
                "ko_chunked": "이러한 행동은 기대를 만들어낸다 / 그들이 부응하지 못할 수도 있는, / 그리고 또한 잘못된 자의식을 만든다 / 당신의 아이에게.",
                "ko_full": "이러한 행동은 그들이 부응할 수 없을지도 모르는 기대를 만들고, 또한 당신의 자녀에게 있어 잘못된 자의식을 만든다.",
                "vocab": [
                    {"w": "expectation", "m": "기대, 예상", "note": "동사 expect"},
                    {"w": "live up to", "m": "~에 부응하다, 기대에 미치다", "note": "= meet, fulfill"},
                    {"w": "a false sense of self", "m": "잘못된 자의식/자아상", "note": "진짜 자아가 아닌 꾸며진 자아"}
                ],
                "teaching_points": [
                    {"tag": "동사 병렬", "text": "This behavior를 공통 주어로 하여 creates [V1]와 creates [V2]가 and로 병렬 연결됨."},
                    {"tag": "관계대명사 격", "text": "that절 뒤에 live up to의 목적어(전치사 to의 목적어)가 비어 있으므로 that은 목적격 관계대명사(which 대체 가능)."},
                    {"tag": "빈칸/어휘 대비", "text": "'live up to'와 'false sense of self'는 내신 빈칸 추론 최빈출 핵심 어휘."}
                ]
            },
            {
                "no": 7,
                "en_chunked": "You want your child / to be who they are, / not who they seem to be / as defined by their incredible achievements.",
                "syntax_desc": "You [S] / want [V] / your child [O] / to be [O.C] who they are [보어절], / (not who they seem to be [보어절] (as defined by their incredible achievements) [분사구문]).",
                "ko_chunked": "당신은 당신의 자녀가 되기를 바란다 / 있는 그대로의 그들이, / 보이는 모습의 그들이 아니라 / 그들의 엄청난 업적에 의해 규정된 대로.",
                "ko_full": "당신은 당신의 자녀가 그들의 엄청난 업적에 의해서 규정지어진 대로 보이는 누군가가 아니라 있는 그대로의 그들이 되기를 바란다.",
                "vocab": [
                    {"w": "who they are", "m": "있는 그대로의 그들의 모습", "note": "진정한 본모습"},
                    {"w": "define", "m": "정의하다, 규정짓다", "note": "수동 과거분사 defined"},
                    {"w": "incredible", "m": "엄청난, 믿을 수 없는", "note": "= extraordinary, unbelievable"},
                    {"w": "achievement", "m": "업적, 성취", "note": "동사 achieve"}
                ],
                "teaching_points": [
                    {"tag": "5형식 want", "text": "want + 목적어(your child) + 목적격 보어(to be). to부정사 목적격 보어 구조 짚기."},
                    {"tag": "A, not B 대조", "text": "'who they are'(진짜 자아)와 'who they seem to be as defined by...'(외적 업적으로 포장된 자아)의 강력한 의미 대조."},
                    {"tag": "분사구문", "text": "as (they are) defined by: 주어와 be동사가 생략된 수동 분사구문."}
                ]
            },
            {
                "no": 8,
                "en_chunked": "If not, / you could end up with / a driven perfectionist child / or perhaps a drop-out, / or worse.",
                "syntax_desc": "(If not) [부사절 생략] / you [S] / could end up with [V] / a driven perfectionist child [O] / or (perhaps) a drop-out [O], / or worse.",
                "ko_chunked": "만약 그렇지 않다면, / 당신은 결국 마주하게 될 수 있다 / 강박적인 완벽주의자 아이나 / 혹은 아마도 학업 중단자, / 또는 그보다 더 나쁜 결과를.",
                "ko_full": "그렇지 않으면, 당신은 결국 지나친 완벽주의자 아이 또는 아마도 학업 중단자이거나 그보다 더 안 좋은 것을 마주하게 될 것이다.",
                "vocab": [
                    {"w": "If not", "m": "그렇지 않다면", "note": "= If you don't do so"},
                    {"w": "end up with", "m": "결국 ~하게 되다, ~로 끝나다", "note": "= wind up with"},
                    {"w": "driven", "m": "강박에 사로잡힌, 쫓기는", "note": "drive의 분사형 형용사"},
                    {"w": "perfectionist", "m": "완벽주의자", "note": "명사"},
                    {"w": "drop-out", "m": "중퇴자, 낙오자", "note": "탈락자"}
                ],
                "teaching_points": [
                    {"tag": "조건절 환원", "text": "If not = If you do not accept your child for who they are (아이를 있는 그대로 받아들이지 않는다면)."},
                    {"tag": "양극단의 파국", "text": "'driven perfectionist'(압박으로 인한 극단적 완벽주의) vs 'drop-out'(기대에 못 미쳐 포기해버리는 낙오자)의 양극단 비극을 설명."}
                ]
            }
        ]
    },
    {
        "unit": "03강 05번",
        "theme": "긍정적인 자기 선언을 통한 삶의 긍정적 변화 (Transforming Challenges into Magic Through Positive Statements)",
        "summary": "우리가 겪는 일상의 어려움을 긍정적인 문장(자기 확언)으로 전환하여 적는 것만으로도 사고방식과 행동에 마법 같은 긍정적 변화가 일어난다.",
        "logic_flow": [
            {"step": "도입 (1~4문장)", "desc": "영화 신데렐라처럼 일상에서도 마법을 일으킬 수 있는 비결 소개"},
            {"step": "전개 (5~8문장)", "desc": "구체적인 실천법: 겪고 있는 어려움을 긍정적 진술문으로 바꾸어 적기 (아침 기상 예시)"},
            {"step": "결론 (9~11문장)", "desc": "글쓰기를 통해 생각과 행동이 전환되며 강력하고 긍정적인 힘을 얻게 됨"}
        ],
        "key_grammar": [
            "관계대명사 what (선행사 포함, what we all wish for to happen)",
            "명령문 병렬 (Write down all... Just change...)",
            "목적격 관계대명사의 생략 (all the real-time challenges [that] you face and deal with)",
            "the way + 주어 동사 (관계부사 how 생략 또는 대용: the way you think and act)"
        ],
        "sentences": [
            {
                "no": 1,
                "en_chunked": "Magic is / what we all wish for / to happen in our life.",
                "syntax_desc": "Magic [S] / is [V] / what we all wish for to happen in our life [C: 관계대명사절].",
                "ko_chunked": "마법은 ~이다 / 우리 모두가 바라는 바 / 우리의 삶에서 일어나기를.",
                "ko_full": "마법은 우리 모두가 자신의 삶에서 일어나기를 바라는 바이다.",
                "vocab": [
                    {"w": "magic", "m": "마법, 신비로운 일", "note": "글의 중심 소재"},
                    {"w": "wish for A to-V", "m": "A가 ~하기를 소망하다", "note": "wish for something to happen"}
                ],
                "teaching_points": [
                    {"tag": "관계대명사 what", "text": "what은 the thing which로 풀 수 있으며, 선행사를 포함하여 보어절을 이끎. what 자리에 that을 쓰지 않도록 주의!"},
                    {"tag": "구문", "text": "wish for 뒤에 to happen의 의미상 주어가 생략되거나, 'for something to happen' 구조로 확장됨."}
                ]
            },
            {
                "no": 2,
                "en_chunked": "Do you love the movie Cinderella / like me?",
                "syntax_desc": "Do you love [V] / the movie Cinderella [O] / (like me) [M]?",
                "ko_chunked": "여러분도 영화 '신데렐라'를 사랑하는가 / 나처럼?",
                "ko_full": "여러분도 나처럼 '신데렐라' 영화를 사랑하는가?",
                "vocab": [
                    {"w": "like", "m": "~처럼, ~같이", "note": "전치사 (= as)"}
                ],
                "teaching_points": [
                    {"tag": "흥미 유발 질문", "text": "누구나 아는 동화/영화 신데렐라(마법의 상징)를 언급하며 독자의 주의를 환기하고 친근감 형성."}
                ]
            },
            {
                "no": 3,
                "en_chunked": "Well, in real life, / you can also create magic.",
                "syntax_desc": "(Well, in real life) [M] / you [S] / can (also) create [V] / magic [O].",
                "ko_chunked": "그러면, 실제 삶에서도, / 여러분 또한 마법을 만들 수 있다.",
                "ko_full": "그러면, 실제 삶에서, 여러분도 마법을 만들 수 있다.",
                "vocab": [
                    {"w": "in real life", "m": "실제 삶에서, 현실에서", "note": "영화와 현실의 연결"},
                    {"w": "create", "m": "만들다, 창조하다", "note": "= produce, generate"}
                ],
                "teaching_points": [
                    {"tag": "주제 전환", "text": "가상의 영화에서 현실 세계로 화제를 전환하며 '현실에서의 마법 창조'라는 주제 본격 제시."}
                ]
            },
            {
                "no": 4,
                "en_chunked": "Here's the trick.",
                "syntax_desc": "Here [부사 M] / is [V] / the trick [S]. (도치 구문)",
                "ko_chunked": "여기 그 비결(요령)이 있다.",
                "ko_full": "여기 그 요령이 있다.",
                "vocab": [
                    {"w": "trick", "m": "비결, 요령, 묘책", "note": "= secret, key, method"}
                ],
                "teaching_points": [
                    {"tag": "신호탄 문장", "text": "구체적인 방법론이 뒤이어 나올 것임을 예고하는 간결한 브릿지 문장."}
                ]
            },
            {
                "no": 5,
                "en_chunked": "Write down / all the real-time challenges / that you face and deal with.",
                "syntax_desc": "Write down [동사구 V: 명령문] / all the real-time challenges [O] / <that you [S] face and deal with [V]> [목적격 관계대명사절].",
                "ko_chunked": "적어보라 / 모든 실시간의 어려움들을 / 당신이 직면하고 다루는.",
                "ko_full": "여러분이 직면하여 처리하는 모든 실시간의 어려움을 적으라.",
                "vocab": [
                    {"w": "write down", "m": "적다, 기록하다", "note": "= note down, jot down"},
                    {"w": "real-time", "m": "실시간의, 현재 진행형의", "note": "현재 겪고 있는"},
                    {"w": "challenge", "m": "어려움, 난제, 도전", "note": "= difficulty, obstacle"},
                    {"w": "deal with", "m": "처리하다, 대처하다", "note": "= cope with, handle"}
                ],
                "teaching_points": [
                    {"tag": "명령문", "text": "동사원형 Write down으로 시작하는 명령문(첫 번째 실천 단계)."},
                    {"tag": "목적격 관계대명사", "text": "that은 face와 deal with의 공통 목적어 역할을 하므로 목적격 관계대명사이며 생략 가능."}
                ]
            },
            {
                "no": 6,
                "en_chunked": "Just change / the challenge statement / into positive statements.",
                "syntax_desc": "(Just) [부사] / change [V: 명령문] / the challenge statement [O] / (into positive statements) [M].",
                "ko_chunked": "그저 바꾸라 / 그 어려움에 관한 진술을 / 긍정적인 진술들로.",
                "ko_full": "그 어려움에 관한 진술을 그저 긍정적인 진술로 바꾸라.",
                "vocab": [
                    {"w": "change A into B", "m": "A를 B로 바꾸다", "note": "= transform/turn A into B"},
                    {"w": "statement", "m": "진술, 진술문", "note": "동사 state (진술하다)"},
                    {"w": "positive", "m": "긍정적인", "note": "반의어 negative"}
                ],
                "teaching_points": [
                    {"tag": "핵심 행위", "text": "A(어려움 진술)를 B(긍정 진술)로 바꾸는 것이 바로 글쓴이가 말하는 '마법의 트릭'."}
                ]
            },
            {
                "no": 7,
                "en_chunked": "Let me give you / an example here.",
                "syntax_desc": "Let [사역동사 V] / me [O] / give [O.C: 동사원형] / you [I.O] / an example [D.O] / (here) [M].",
                "ko_chunked": "내가 제시해 보겠다 / 여러분에게 한 가지 예를 / 여기서.",
                "ko_full": "여기서 여러분에게 한 예시를 제시하겠다.",
                "vocab": [
                    {"w": "give an example", "m": "예를 들다", "note": "= provide an instance"}
                ],
                "teaching_points": [
                    {"tag": "사역동사 구문", "text": "Let + 목적어(me) + 동사원형(give). give는 다시 4형식(you에게 an example을) 구조를 취함."}
                ]
            },
            {
                "no": 8,
                "en_chunked": "If you struggle with / getting up early in the morning, / then write a positive statement / such as / \"I get up early in the morning / at 5:00 am every day.\"",
                "syntax_desc": "<If you [S] struggle with [V] getting up early in the morning [동명사 목적어 O]>, / (then) write [V: 명령문] / a positive statement [O] / (such as \"...\") [전치사구 수식 M].",
                "ko_chunked": "만약 당신이 어려움을 겪는다면 / 아침에 일찍 일어나는 것에, / 그렇다면 긍정적 진술을 쓰라 / ~와 같은 / \"나는 아침 일찍 일어난다 / 매일 아침 5시에.\"",
                "ko_full": "만약 여러분이 아침 일찍 일어나는 것에 어려움을 겪는다면, 그러면 '나는 매일 일찍 아침 5시에 일어난다.'와 같은 긍정적인 진술을 쓰라.",
                "vocab": [
                    {"w": "struggle with", "m": "~로 고심하다, 어려움을 겪다", "note": "전치사 with + 동명사"},
                    {"w": "such as", "m": "~와 같은", "note": "예시 도입 전치사구 (= like)"}
                ],
                "teaching_points": [
                    {"tag": "전치사의 목적어", "text": "struggle with 뒤에 명사/동명사 상당어구가 옴(getting up). get up으로 쓰지 않도록 지도."},
                    {"tag": "현재형 확언(Affirmation)", "text": "미래형('일어날 것이다')이 아닌 현재형('일어난다')으로 단언하여 뇌에 각인시키는 방식임을 설명."}
                ]
            },
            {
                "no": 9,
                "en_chunked": "Once you write these statements, / get ready / to witness magic and confidence.",
                "syntax_desc": "<Once you [S] write [V] these statements [O]>, / get ready [V: 명령문] / (to witness magic and confidence) [부사적 용법 M].",
                "ko_chunked": "일단 당신이 이 진술들을 적고 나면, / 준비하라 / 마법과 자신감을 목격할.",
                "ko_full": "일단 여러분이 이러한 진술을 적는다면, 마법과 자신감을 목격할 준비를 하라.",
                "vocab": [
                    {"w": "once", "m": "일단 ~하면, ~하자마자", "note": "접속사"},
                    {"w": "witness", "m": "목격하다, 경험하다", "note": "= see, observe"},
                    {"w": "confidence", "m": "자신감, 확신", "note": "형용사 confident"}
                ],
                "teaching_points": [
                    {"tag": "접속사 Once", "text": "조건/시간의 부사절을 이끄는 접속사 Once(일단 ~하기만 하면). 주절은 get ready의 명령문 구조."},
                    {"tag": "숙어", "text": "get ready to-V (~할 준비를 하다)."}
                ]
            },
            {
                "no": 10,
                "en_chunked": "You will be surprised / that just by writing these statements, / there is a shift / in the way you think and act.",
                "syntax_desc": "You [S] / will be surprised [V: 수동태] / <that (just by writing these statements) [전치사구 M], / there is [V] / a shift [S] / (in the way <you think and act>) [관계부사절 대용 M]>.",
                "ko_chunked": "여러분은 놀라게 될 것이다 / 단지 이 진술들을 적는 것만으로도, / 변화가 있다는 것에 / 여러분이 생각하고 행동하는 방식에.",
                "ko_full": "여러분은 단지 이러한 진술을 적음으로써 여러분이 생각하고 행동하는 방식에 변화가 있다는 것에 놀랄 것이다.",
                "vocab": [
                    {"w": "surprised", "m": "놀란", "note": "감정 수동태 be surprised that"},
                    {"w": "by -ing", "m": "~함으로써", "note": "수단/방법"},
                    {"w": "shift", "m": "변화, 전환", "note": "= change, transition"},
                    {"w": "the way", "m": "~하는 방식", "note": "= how (둘 중 하나만 사용)"}
                ],
                "teaching_points": [
                    {"tag": "관계부사 how의 주의점 ★", "text": "'the way you think and act'에서 the way와 how는 절대 나란히 쓸 수 없음(the way how는 문법적 오류!). the way 대신 how만 쓰거나 the way in which/that은 가능."},
                    {"tag": "감정의 분사", "text": "사람 주어(You)가 감정을 느끼는 것이므로 surprising이 아닌 surprised가 정답."}
                ]
            },
            {
                "no": 11,
                "en_chunked": "Suddenly / you feel more powerful and positive.",
                "syntax_desc": "(Suddenly) [부사 M] / you [S] / feel [V: 감각동사] / more powerful and positive [보어 C: 형용사 병렬].",
                "ko_chunked": "어느 순간 / 당신은 더 강력하고 긍정적이라고 느끼게 된다.",
                "ko_full": "어느 순간 여러분은 더 강력하고 긍정적이라고 느끼게 된다.",
                "vocab": [
                    {"w": "suddenly", "m": "갑자기, 어느 순간", "note": "부사"},
                    {"w": "powerful", "m": "강력한, 힘 있는", "note": "명사 power"},
                    {"w": "positive", "m": "긍정적인", "note": "심리적 상태"}
                ],
                "teaching_points": [
                    {"tag": "2형식 감각동사", "text": "feel 뒤에는 형용사 보어가 와야 하므로 부사(powerfully, positively)가 올 수 없음."},
                    {"tag": "결론 요약", "text": "글쓰기(선언문)라는 물리적 행위가 내면의 심리와 행동을 실제로 바꾸어놓는 최종 결과(마법) 서술."}
                ]
            }
        ]
    },
    {
        "unit": "04강 04번",
        "theme": "자조 집단과 긍정적 에너지의 파동 (Overcoming Helplessness Through High-Vibration Groups)",
        "summary": "무력감과 우울에 빠졌을 때 같은 문제를 이미 극복한 사람들과 함께하면, 그들의 긍정적 파동과 에너지가 전이되어 내면의 긍정적 사고가 다시 살아난다.",
        "logic_flow": [
            {"step": "도입 (1~2문장)", "desc": "무력감 탈출의 유효한 기술: 문제를 해결해 본 사람들과 함께하기 (자조 집단의 힘)"},
            {"step": "전개 (3~5문장)", "desc": "부정적 상태의 원인(부정적 사고 형태에 에너지 집중)과 높은 진동을 가진 사람들과 함께 있는 것의 이점"},
            {"step": "결론 (6~7문장)", "desc": "‘승자들과 어울리기’: 의식 차원의 긍정 에너지 전이와 잠재된 긍정적 사고의 재점화"}
        ],
        "key_grammar": [
            "수일치 주의 긴 주어부 (One valuable technique ... is to choose...)",
            "전치사 + 관계대명사 (the problem with which we struggle)",
            "to부정사 주어 (Merely to be in their presence is beneficial)",
            "수동태 및 동명사 목적격 보어 (this is called \"hanging out with the winners\")"
        ],
        "sentences": [
            {
                "no": 1,
                "en_chunked": "One valuable technique / for getting out of helplessness, depression, / and situations which are predominantly being run / by the thought, \"I can't,\" / is to choose to be / with other persons / who have resolved the problem / with which we struggle.",
                "syntax_desc": "One valuable technique [핵심주어 S] (for getting out of helplessness, depression, and situations <which are predominantly being run by the thought, \"I can't\">) [수식구 M] / is [동사 V] / to choose to be [보어 C] (with other persons <who have resolved the problem <with which we struggle>>).",
                "ko_chunked": "한 가지 유용한 기술은 / 무력감, 우울감, / 그리고 현저하게 지배당하고 있는 상황들에서 벗어나기 위한 / '나는 할 수 없어'라는 생각에 의해, / 함께 있기를 선택하는 것이다 / 다른 사람들과 / 그 문제를 해결해 본 / 우리가 분투하고 있는.",
                "ko_full": "무력함, 우울감, 그리고 '나는 할 수 없어'라는 생각에 의해 현저히 지배당하는 상황에서 벗어나기 위한 한 가지 유용한 기술은 우리가 분투하고 있는 문제를 해결해 본 타인과 함께 있기로 선택하는 것이다.",
                "vocab": [
                    {"w": "helplessness", "m": "무력감, 무기력", "note": "형용사 helpless"},
                    {"w": "depression", "m": "우울감, 우울증", "note": "동사 depress"},
                    {"w": "predominantly", "m": "현저히, 지배적으로", "note": "= mainly, mostly"},
                    {"w": "be run by", "m": "~에 의해 지배되다/운영되다", "note": "진행형 수동태 being run"},
                    {"w": "struggle with", "m": "~와 씨름하다, 고군분투하다", "note": "자동사+전치사"}
                ],
                "teaching_points": [
                    {"tag": "주어-동사 수일치 ★", "text": "문장의 핵심 주어는 'One valuable technique'(단수)이므로 저 멀리 떨어진 본동사는 'is'가 됨. (are 오답 주의)"},
                    {"tag": "전치사 + 관계대명사 ★", "text": "'with which we struggle': struggle with the problem에서 with가 앞으로 이동한 완전한 절 구조. which 뒤에 with가 남아있는지 확인."},
                    {"tag": "진행형 수동태", "text": "'are predominantly being run': be + being + p.p. 형태의 현재진행 수동태 구조."}
                ]
            },
            {
                "no": 2,
                "en_chunked": "This is / one of the great powers / of self-help groups.",
                "syntax_desc": "This [S] / is [V] / one [C] (of the great powers of self-help groups) [M].",
                "ko_chunked": "이것이 바로 ~이다 / 커다란 힘 중 하나 / 자조 집단들의.",
                "ko_full": "이것은 자조 집단의 큰 힘 중 하나이다.",
                "vocab": [
                    {"w": "self-help group", "m": "자조 집단", "note": "공통 문제를 가진 이들이 돕는 모임"},
                    {"w": "one of the 복수명사", "m": "~들 중 하나", "note": "powers 복수형 확인"}
                ],
                "teaching_points": [
                    {"tag": "자조 집단 개념 설명", "text": "단주 모임(AA) 등 유사한 고통을 겪고 회복한 사람들의 연대 모임임을 학생들에게 배경지식으로 안내."}
                ]
            },
            {
                "no": 3,
                "en_chunked": "When we are in a negative state, / we have given a lot of energy / to negative thought forms, / and the positive thought forms are weak.",
                "syntax_desc": "<When we [S] are [V] (in a negative state) [M]>, / we [S] / have given [V] / a lot of energy [O] / (to negative thought forms) [M], / and the positive thought forms [S] / are [V] / weak [C].",
                "ko_chunked": "우리가 부정적인 상태에 있을 때, / 우리는 많은 에너지를 투입해 왔다 / 부정적인 사고 형태들에, / 그리고 긍정적인 사고 형태들은 약하다.",
                "ko_full": "우리가 부정적인 상태에 있을 때, 우리는 부정적인 사고 형태에 많은 에너지를 투입해 왔고 긍정적인 사고 형태는 약하다.",
                "vocab": [
                    {"w": "thought form", "m": "사고 형태, 생각의 패턴", "note": "생각의 고착화"},
                    {"w": "state", "m": "상태", "note": "= condition"}
                ],
                "teaching_points": [
                    {"tag": "대조 구조", "text": "negative thought forms (강화됨) vs positive thought forms (약화됨)의 에너지 불균형 서술."},
                    {"tag": "현재완료", "text": "have given: 과거부터 지금까지 부정적 생각에 에너지를 쏟아부어 온 누적 상태를 표현."}
                ]
            },
            {
                "no": 4,
                "en_chunked": "Those who are in a higher vibration / are free of the energy / from their negative thoughts / and have energized / positive thought forms.",
                "syntax_desc": "Those <who are in a higher vibration> [S] / are [V1] / free [C] (of the energy from their negative thoughts) / and have energized [V2: 현재완료] / positive thought forms [O].",
                "ko_chunked": "더 높은 진동(에너지 상태)에 있는 사람들은 / 그 에너지로부터 자유롭고 / 그들의 부정적 생각에서 나오는 / 활기를 불어넣어 왔다 / 긍정적인 사고 형태에.",
                "ko_full": "더 높은 진동에 있는 사람들은 그들의 부정적인 사고에서 나오는 에너지가 없고, 긍정적인 사고 형태를 활기 띠게 해 왔다.",
                "vocab": [
                    {"w": "Those who ~", "m": "~하는 사람들", "note": "복수 취급"},
                    {"w": "vibration", "m": "진동, 파동, 기운", "note": "심리적/에너지 상태"},
                    {"w": "be free of", "m": "~이 없다, ~로부터 벗어나다", "note": "= be devoid of / free from"},
                    {"w": "energize", "m": "활기를 북돋우다, 에너지를 주다", "note": "= invigorate, vitalize"}
                ],
                "teaching_points": [
                    {"tag": "주어-동사 병렬", "text": "Those who ~를 주어로 하여 are [V1]과 have energized [V2]가 and로 병렬 연결됨."},
                    {"tag": "Those who 복수 취급", "text": "who are 및 본동사 are 모두 복수 동사임을 확인."}
                ]
            },
            {
                "no": 5,
                "en_chunked": "Merely to be in their presence / is beneficial.",
                "syntax_desc": "(Merely) to be in their presence [to부정사 주어 S] / is [V] / beneficial [C].",
                "ko_chunked": "단지 그들이 있는 곳에 머무는 것만으로도 / 유익하다.",
                "ko_full": "단지 그들이 있는 자리에 있기만 하는 것도 유익하다.",
                "vocab": [
                    {"w": "merely", "m": "단지, 그저", "note": "= only, simply"},
                    {"w": "presence", "m": "존재, 참석, 함께 있음", "note": "반의어 absence"},
                    {"w": "beneficial", "m": "유익한, 이로운", "note": "= helpful, advantageous"}
                ],
                "teaching_points": [
                    {"tag": "to부정사 주어", "text": "to be in their presence가 문장 주어이므로 단수 취급하여 동사 'is'가 옴."},
                    {"tag": "핵심 메시지", "text": "말을 많이 하거나 무언가를 배우지 않아도, 긍정적인 에너지를 지닌 이의 '곁에 있는 것(presence)' 자체만으로도 영향받는다는 점 강조."}
                ]
            },
            {
                "no": 6,
                "en_chunked": "In some self-help groups, / this is called / \"hanging out with the winners.\"",
                "syntax_desc": "(In some self-help groups) [M], / this [S] / is called [V: 수동태] / \"hanging out with the winners\" [보어 C: 목적격 보어 잔존].",
                "ko_chunked": "일부 자조 집단에서는, / 이것을 부른다 / '승자들과 어울리기'라고.",
                "ko_full": "일부 자조 집단에서 이것은 '승자들과 어울리기'라고 불린다.",
                "vocab": [
                    {"w": "hang out with", "m": "~와 어울리다, 시간을 보내다", "note": "구어적 표현"},
                    {"w": "winner", "m": "승자, 문제를 극복한 사람", "note": "비유적 표현"}
                ],
                "teaching_points": [
                    {"tag": "5형식 수동태", "text": "call A B(A를 B라 부르다)의 수동태로 A is called B. 뒤에 남은 'hanging out...'은 보어 역할."},
                    {"tag": "winner의 문맥적 의미", "text": "여기서 winner는 돈을 많이 번 사람이 아니라 '부정적 생각과 문제를 극복해 낸 사람'을 의미."}
                ]
            },
            {
                "no": 7,
                "en_chunked": "The benefit here is / on the psychic level of consciousness, / and there is a transfer of positive energy / and relighting / of one's own latent positive thought forms.",
                "syntax_desc": "The benefit here [S] / is [V] / (on the psychic level of consciousness) [M], / and there is [V] / a transfer of positive energy [S1] / and relighting [S2] (of one's own latent positive thought forms).",
                "ko_chunked": "여기에서의 이점은 ~이다 / 의식의 정신적 차원에 있는, / 그리고 긍정적인 에너지의 전달과 / 다시 불을 붙임이 있다 / 자신의 잠재적인 긍정적 사고 형태들에 대한.",
                "ko_full": "여기에서의 이점은 의식의 정신적 수준에 있으며, 긍정적인 에너지의 전달과 자신의 잠재적인 긍정적 사고 형태의 재점화가 있다.",
                "vocab": [
                    {"w": "psychic", "m": "정신적인, 심리적인", "note": "= psychological, mental"},
                    {"w": "consciousness", "m": "의식", "note": "형용사 conscious"},
                    {"w": "transfer", "m": "전달, 전이, 이동", "note": "동사 transfer"},
                    {"w": "relighting", "m": "재점화, 다시 불붙이기", "note": "동명사"},
                    {"w": "latent", "m": "잠재적인, 숨어 있는", "note": "= dormant, hidden"}
                ],
                "teaching_points": [
                    {"tag": "핵심 어휘 ★", "text": "'latent(잠재적인)'는 내신 및 수능 어휘 문제 단골! dormant, hidden과 동의어."},
                    {"tag": "there is 구문 병렬", "text": "there is 뒤에 transfer [S1]와 relighting [S2]가 병렬되어 있음."}
                ]
            }
        ]
    },
    {
        "unit": "04강 05번",
        "theme": "오감(Five Senses)의 한계와 동물의 다양한 감각 체계 (Challenging Aristotle's Five Senses)",
        "summary": "아리스토텔레스의 전통적인 5감각 분류는 인간 내부의 신체 인식이나 균형 감각을 놓쳤을 뿐만 아니라, 동물들의 고유하고 다양한 감각을 포괄하지 못하므로 범주에 억지로 끼워 맞추지 말고 있는 그대로 연구해야 한다.",
        "logic_flow": [
            {"step": "도입 (1~3문장)", "desc": "감각의 개수에 대한 전통적 상식(아리스토텔레스의 5감각)과 철학자 맥퍼슨의 의문 제기"},
            {"step": "전개 (4~7문장)", "desc": "인간에게 누락된 감각(신체 인식, 균형감각)과 5감각으로 분류하기 힘든 동물의 감각(척추동물 후각계, 뱀의 열 감지)"},
            {"step": "결론 (8~9문장)", "desc": "감각은 한정된 종류로 나뉠 수 없으므로, 아리스토텔레스식 양동이에 밀어 넣지 말고 본래 모습대로 연구해야 함"}
        ],
        "key_grammar": [
            "주격 관계대명사 수일치 (perception ... which is different / sense of balance which has links)",
            "비교급 강조 부사 (even harder: much, still, far, a lot 등과 호환, very 불가)",
            "전치사 + 동명사 (for detecting odors, instead of trying to push)",
            "what they are (있는 그대로의 모습)"
        ],
        "sentences": [
            {
                "no": 1,
                "en_chunked": "Consider / the seemingly simple question / How many senses are there?",
                "syntax_desc": "Consider [동사 V: 명령문] / the seemingly simple question [O] / (\"How many senses are there?\") [동격 질문].",
                "ko_chunked": "생각해 보라 / 겉보기에 단순한 질문을 / '얼마나 많은 감각이 존재하는가?'라는.",
                "ko_full": "'얼마나 많은 감각이 존재하는가?'라는 겉으로 보기에 단순한 질문을 고려해 보라.",
                "vocab": [
                    {"w": "consider", "m": "고려하다, 생각하다", "note": "명령문으로 주의 집중"},
                    {"w": "seemingly", "m": "겉보기에, 외견상으로", "note": "= apparently (형용사 수식 부사)"}
                ],
                "teaching_points": [
                    {"tag": "품사 수식 관계", "text": "부사 seemingly가 형용사 simple을 수식하고, simple이 명사 question을 수식하는 구조."},
                    {"tag": "도입", "text": "단순해 보이지만 실제로는 복잡한 논쟁거리임을 암시."}
                ]
            },
            {
                "no": 2,
                "en_chunked": "Around 2,370 years ago, / Aristotle wrote that / there are five, / in both humans and animals ─ / sight, hearing, smell, taste, and touch.",
                "syntax_desc": "(Around 2,370 years ago) [M], / Aristotle [S] / wrote [V] / <that there are five [senses] [S], (in both humans and animals) [M] ─ sight, hearing, smell, taste, and touch [동격 부연]> [that절 목적어].",
                "ko_chunked": "약 2,370년 전에, / 아리스토텔레스는 썼다 / 다섯 가지가 존재한다고, / 인간과 동물 모두에게 ─ / 시각, 청각, 후각, 미각, 그리고 촉각.",
                "ko_full": "약 2,370년 전 Aristotle은 인간과 동물 둘 다에게 시각, 청각, 후각, 미각, 그리고 촉각의 다섯(감각)이 있다고 썼다.",
                "vocab": [
                    {"w": "both A and B", "m": "A와 B 둘 다", "note": "상관접속사"},
                    {"w": "sight, hearing, smell, taste, touch", "m": "시각, 청각, 후각, 미각, 촉각", "note": "전통적인 오감(Five Senses)"}
                ],
                "teaching_points": [
                    {"tag": "five 뒤의 생략", "text": "five 뒤에 명사 'senses'가 생략되어 있음."},
                    {"tag": "통념 제시", "text": "수세기에 걸쳐 통용된 아리스토텔레스의 전통적 5감각론(통념)을 먼저 제시."}
                ]
            },
            {
                "no": 3,
                "en_chunked": "However, / according to the philosopher Fiona Macpherson, / there are reasons to doubt it.",
                "syntax_desc": "(However) [연결사 M], / (according to the philosopher Fiona Macpherson) [M], / there are [V] / reasons [S] (to doubt it) [형용사적 용법 M].",
                "ko_chunked": "그러나, / 철학자 피오나 맥퍼슨에 따르면, / 의심할 이유들이 존재한다 / 그것을.",
                "ko_full": "그러나 철학자 Fiona Macpherson에 따르면, 그것을 의심할 이유가 존재한다.",
                "vocab": [
                    {"w": "according to", "m": "~에 따르면", "note": "출처/의견 인용"},
                    {"w": "doubt", "m": "의심하다, 의문을 품다", "note": "= question, challenge"}
                ],
                "teaching_points": [
                    {"tag": "글의 흐름 전환", "text": "However로 통념을 뒤집으며 글의 본론 시작. it이 가리키는 것은 '감각이 5개라는 아리스토텔레스의 주장'."},
                    {"tag": "to부정사 수식", "text": "reasons to doubt it: 명사 reasons를 수식하는 to부정사의 형용사적 용법."}
                ]
            },
            {
                "no": 4,
                "en_chunked": "For a start, / Aristotle missed a few in humans: / the perception of your own body / which is different from touch / and the sense of balance / which has links to both touch and vision.",
                "syntax_desc": "(For a start) [M], / Aristotle [S] / missed [V] / a few [senses] [O] (in humans) [M]: / the perception of your own body <which is different from touch> [동격1] / and the sense of balance <which has links to both touch and vision> [동격2].",
                "ko_chunked": "우선, / 아리스토텔레스는 인간에게서 몇 가지를 놓쳤다: / 자신 신체에 대한 인식 / 촉각과는 다른, / 그리고 균형 감각 / 촉각과 시각 모두에 연관되어 있는.",
                "ko_full": "우선, Aristotle은 인간에게서 몇 가지를 빠뜨렸는데, 그것은 촉각과는 다른 여러분 자신의 신체에 대한 인식과, 촉각과 시각 모두에 관련되어 있는 균형 감각이었다.",
                "vocab": [
                    {"w": "for a start", "m": "우선, 첫째로", "note": "= to begin with, first of all"},
                    {"w": "perception", "m": "지각, 인식", "note": "동사 perceive"},
                    {"w": "proprioception", "m": "(참고) 고유수용성감각", "note": "자신의 신체 위치 감각"},
                    {"w": "the sense of balance", "m": "균형 감각", "note": "평형감각 (전정기관)"},
                    {"w": "have links to", "m": "~와 연관되다", "note": "= be connected with"}
                ],
                "teaching_points": [
                    {"tag": "주격 관계대명사 수일치", "text": "which is different (선행사 perception 단수) 및 which has links (선행사 sense of balance 단수) 수일치 점검."},
                    {"tag": "내용 일치", "text": "아리스토텔레스가 놓친 인간의 감각 2가지: 1) 촉각과 다른 신체 인식 감각, 2) 균형 감각."}
                ]
            },
            {
                "no": 5,
                "en_chunked": "Other animals have senses / that are even harder to categorize.",
                "syntax_desc": "Other animals [S] / have [V] / senses [O] / <that are even harder to categorize> [주격 관계대명사절].",
                "ko_chunked": "다른 동물들은 감각들을 가지고 있다 / 분류하기가 훨씬 더 어려운.",
                "ko_full": "다른 동물들은 훨씬 더 범주화하기 어려운 감각을 가지고 있다.",
                "vocab": [
                    {"w": "categorize", "m": "범주화하다, 분류하다", "note": "= classify, sort"},
                    {"w": "even", "m": "훨씬 (비교급 강조)", "note": "= much, still, far, a lot"}
                ],
                "teaching_points": [
                    {"tag": "비교급 강조 부사 ★", "text": "even harder: 비교급 harder를 수식. 'very harder'는 절대 불가함을 학생들에게 반드시 주지시킬 것."},
                    {"tag": "인간에서 동물로의 확장", "text": "인간의 추가 감각에 이어 동물계의 더 특이한 감각들로 논지가 확장됨."}
                ]
            },
            {
                "no": 6,
                "en_chunked": "Many vertebrates have a different sense system / for detecting odors.",
                "syntax_desc": "Many vertebrates [S] / have [V] / a different sense system [O] / (for detecting odors) [전치사구 M].",
                "ko_chunked": "많은 척추동물들은 다른 감각 체계를 가지고 있다 / 냄새를 감지하기 위한.",
                "ko_full": "많은 척추동물은 냄새를 탐지하기 위한 다른 감각 체계를 가지고 있다.",
                "vocab": [
                    {"w": "vertebrate", "m": "척추동물", "note": "무척추동물 invertebrate"},
                    {"w": "detect", "m": "감지하다, 탐지하다", "note": "명사 detection"},
                    {"w": "odor", "m": "냄새, 악취", "note": "= smell, scent"}
                ],
                "teaching_points": [
                    {"tag": "전치사 + 동명사", "text": "for detecting odors: 전치사 for 뒤에 동명사 detecting."},
                    {"tag": "동물 감각 예시 1", "text": "야콥슨 기관(서비골 기관) 등 인간의 일반적인 후각과는 완전히 다른 척추동물의 냄새 감지 시스템."}
                ]
            },
            {
                "no": 7,
                "en_chunked": "Some snakes can detect / the body heat of their prey.",
                "syntax_desc": "Some snakes [S] / can detect [V] / the body heat of their prey [O].",
                "ko_chunked": "어떤 뱀들은 감지할 수 있다 / 그들의 먹잇감의 체열을.",
                "ko_full": "어떤 뱀은 그들의 먹잇감의 체열을 감지할 수 있다.",
                "vocab": [
                    {"w": "body heat", "m": "체열, 체온", "note": "적외선 감지"},
                    {"w": "prey", "m": "먹잇감, 사냥감", "note": "포식자 predator"}
                ],
                "teaching_points": [
                    {"tag": "동물 감각 예시 2", "text": "뱀의 피트 기관(pit organ)을 통한 적외선/체열 감지 감각은 전통 5감각(시·청·후·미·촉) 어디에도 속하지 않음."}
                ]
            },
            {
                "no": 8,
                "en_chunked": "These examples tell us that / \"senses cannot be clearly divided / into a limited number of specific kinds,\" / Macpherson wrote in The Senses.",
                "syntax_desc": "These examples [S] / tell [V: 4형식] / us [I.O] / <that \"senses [S] cannot be clearly divided [V: 수동태] (into a limited number of specific kinds) [M]\"> [D.O], / Macpherson [S] / wrote [V] (in The Senses) [M].",
                "ko_chunked": "이러한 사례들은 우리에게 말해준다 / \"감각들은 명확하게 나누어질 수 없다는 것을 / 제한된 수의 특정한 종류로\"라고, / 맥퍼슨은 'The Senses'에 썼다.",
                "ko_full": "Macpherson이 The Senses에서 쓰기를, 이러한 사례는 우리에게 \"감각은 제한된 수의 특정한 종류로 명확하게 나누어지지 않을 수 있다\"는 것을 알려 준다.",
                "vocab": [
                    {"w": "divide into", "m": "~로 나누다/구분하다", "note": "수동태 be divided into"},
                    {"w": "a limited number of", "m": "제한된 수의, 한정된 수의", "note": "반의어 unlimited"},
                    {"w": "specific", "m": "특정한, 구체적인", "note": "반의어 general"}
                ],
                "teaching_points": [
                    {"tag": "핵심 인용문", "text": "맥퍼슨의 저서 인용을 통한 필자의 핵심 주장 뒷받침."},
                    {"tag": "수동태 구문", "text": "senses cannot be clearly divided: 감각이 분류되는 수동태 표현."}
                ]
            },
            {
                "no": 9,
                "en_chunked": "Instead of trying / to push animal senses / into Aristotelian buckets, / we should study them / for what they are.",
                "syntax_desc": "(Instead of trying to push animal senses into Aristotelian buckets) [전치사구 부사구 M], / we [S] / should study [V] / them [O] / (for what they are) [M].",
                "ko_chunked": "노력하는 대신에 / 동물의 감각들을 밀어 넣으려고 / 아리스토텔레스식 양동이(5감각 범주) 안으로, / 우리는 그것들을 연구해야 한다 / 존재하는 그대로.",
                "ko_full": "동물의 감각을 Aristotle의 양동이로 밀어 넣으려고 노력하는 대신, 우리는 그것들을 존재하는 그대로 연구해야 한다.",
                "vocab": [
                    {"w": "instead of -ing", "m": "~하는 대신에", "note": "전치사구"},
                    {"w": "Aristotelian", "m": "아리스토텔레스의", "note": "철학적 전통"},
                    {"w": "bucket", "m": "양동이, (비유) 범주/항목", "note": "인위적 분류 틀"},
                    {"w": "for what they are", "m": "있는 그대로, 본래 모습대로", "note": "as they are"}
                ],
                "teaching_points": [
                    {"tag": "비유적 표현 'Aristotelian buckets' ★", "text": "아리스토텔레스가 정해놓은 5가지 인위적인 감각 분류 틀을 비유함. 함축 의미 추론 최빈출!"},
                    {"tag": "what they are", "text": "the things which they are, 즉 '그것들이 원래 존재하는 모습 그대로'. 앞 문장의 them과 they는 모두 'animal senses'를 지칭."}
                ]
            }
        ]
    },
    {
        "unit": "05강 04번",
        "theme": "진화적 생존 프로그램으로서의 감정 (Emotions as Evolutionary Programs for Survival)",
        "summary": "우리의 감정은 인류의 생존과 적응을 돕기 위해 진화된 일종의 '프로그램'이며, 특정 자극에 직면했을 때 신속하게 주의를 집중시키고 투쟁 혹은 도피 행동을 지시한다.",
        "logic_flow": [
            {"step": "도입 (1~2문장)", "desc": "감정의 존재 이유: 종으로서의 생존 기여 (공포, 분노, 긍정적 감정의 역할)"},
            {"step": "전개 (3~4문장)", "desc": "진화적 '프로그램'으로서의 감정 정의 및 구체적 작동 방식 (공포의 인지 집중, 투쟁-도피, 기억 강화)"},
            {"step": "결론 (5~6문장)", "desc": "감정이 환경 적응과 생존을 돕지 않았다면 인류와 함께 진화해 오지 못했을 것"}
        ],
        "key_grammar": [
            "수동태 구문 (Our emotions are thought to exist: ~라고 여겨진다)",
            "동명사 주어 병렬 (expressing anger helps... and expressing positive emotions helps...)",
            "삽입 분사구문 (that, when triggered, directs...)",
            "가정법 과거완료 (If they had not helped..., they would not have evolved...)"
        ],
        "sentences": [
            {
                "no": 1,
                "en_chunked": "Our emotions are thought to exist / because they have contributed / to our survival as a species.",
                "syntax_desc": "Our emotions [S] / are thought to exist [V: 수동태] / <because they [S] have contributed [V] (to our survival as a species) [전치사구 M]>.",
                "ko_chunked": "우리의 감정들은 존재하는 것으로 여겨진다 / 그것들이 기여해 왔기 때문에 / 하나의 종으로서의 우리의 생존에.",
                "ko_full": "우리의 감정은 그것들이 종으로서 우리의 생존에 기여해 왔기 때문에 존재한다고 여겨진다.",
                "vocab": [
                    {"w": "be thought to V", "m": "~하는 것으로 여겨지다/생각되다", "note": "= It is thought that ~"},
                    {"w": "contribute to", "m": "~에 기여하다, 이바지하다", "note": "전치사 to + 명사"},
                    {"w": "species", "m": "(생물) 종", "note": "단수/복수 형태 동일"}
                ],
                "teaching_points": [
                    {"tag": "구문 전환", "text": "'People think that our emotions exist...' -> 'Our emotions are thought to exist...' 능동-수동 전환 구문."},
                    {"tag": "글의 대주제", "text": "감정의 존재 목적 = '생존(survival)에 기여'."}
                ]
            },
            {
                "no": 2,
                "en_chunked": "Fear has helped us avoid dangers, / expressing anger helps us scare off threats, / and expressing positive emotions helps us bond with others.",
                "syntax_desc": "Fear [S1] / has helped [V1] / us [O1] / avoid [O.C1: 원형] dangers / , expressing anger [동명사S2] / helps [V2] / us [O2] / scare off [O.C2: 원형] threats / , and expressing positive emotions [동명사S3] / helps [V3] / us [O3] / bond [O.C3: 원형] (with others).",
                "ko_chunked": "두려움은 우리가 위험을 피하도록 도와주었고, / 분노를 표현하는 것은 우리가 위협을 겁주어 쫓아내도록 돕고, / 긍정적인 감정을 표현하는 것은 우리가 타인과 유대감을 형성하도록 돕는다.",
                "ko_full": "두려움은 우리가 위험을 피하는 데 도움을 주어 왔고, 분노를 표현하는 것은 우리가 위협을 겁을 주어 쫓아내도록 돕고, 긍정적인 감정을 표현하는 것은 우리가 다른 사람과 유대감을 형성하도록 돕는다.",
                "vocab": [
                    {"w": "scare off", "m": "겁을 주어 쫓아내다", "note": "= frighten away"},
                    {"w": "threat", "m": "위협", "note": "동사 threaten"},
                    {"w": "bond with", "m": "~와 유대감을 형성하다", "note": "= connect with"}
                ],
                "teaching_points": [
                    {"tag": "help + 목적어 + 동사원형/to-V", "text": "help us avoid, help us scare off, help us bond 모두 목적격 보어로 원형부정사가 쓰임."},
                    {"tag": "동명사 주어의 단수 취급", "text": "expressing anger helps [V2]와 expressing positive emotions helps [V3]에서 동명사 주어는 단수 동사 helps를 취함."}
                ]
            },
            {
                "no": 3,
                "en_chunked": "From an evolutionary perspective, / an emotion is a kind of \"program\" / that, when triggered, / directs many of our activities / (including attention, perception, memory, movement, expressions, etc.).",
                "syntax_desc": "(From an evolutionary perspective) [M], / an emotion [S] / is [V] / a kind of \"program\" [C] / <that, [삽입: when (it is) triggered], directs [V] many of our activities [O] (including ...) [M]> [주격 관계대명사절].",
                "ko_chunked": "진화론적 관점에서 볼 때, / 감정은 일종의 '프로그램'이다 / 유발될 때, / 우리의 많은 활동들을 지시하는 / (주의, 지각, 기억, 움직임, 표현 등을 포함하여).",
                "ko_full": "진화적 관점에서, 감정은 유발될 때 (주의, 지각, 기억, 움직임, 표현 등을 포함하는) 우리의 많은 활동을 지시하는 일종의 '프로그램'이다.",
                "vocab": [
                    {"w": "perspective", "m": "관점, 시각", "note": "= viewpoint, standpoint"},
                    {"w": "trigger", "m": "유발하다, 촉발하다", "note": "수동태 과거분사 triggered"},
                    {"w": "direct", "m": "지시하다, 지휘하다, 이끌다", "note": "= guide, command"},
                    {"w": "including", "m": "~을 포함하여", "note": "전치사"}
                ],
                "teaching_points": [
                    {"tag": "관계대명사절 내 삽입구", "text": "that과 본동사 directs 사이에 부사절 'when triggered(유발될 때)'가 삽입됨. 선행사가 a kind of program(단수)이므로 directs의 수일치 확인!"},
                    {"tag": "비유적 정의", "text": "감정을 컴퓨터 '프로그램'에 비유: 자극이 들어오면 일련의 신체/인지 반응을 자동 실행."}
                ]
            },
            {
                "no": 4,
                "en_chunked": "For example, / fear makes us very attentive, / narrows our perceptual focus to threatening stimuli, / will cause us either to face a situation (fight) / or avoid it (flight), / and may cause us to remember an experience more acutely / (so that we avoid the threat in the future).",
                "syntax_desc": "(For example) [M], / fear [S] / makes [V1] us [O] very attentive [O.C: 형용사], / narrows [V2] our perceptual focus to threatening stimuli, / will cause [V3] us [O] either to face a situation (fight) or avoid it (flight) [O.C 병렬], / and may cause [V4] us [O] to remember an experience more acutely [O.C] <so that we avoid the threat in the future> [목적 부사절].",
                "ko_chunked": "예를 들어, / 두려움은 우리를 매우 주의 깊게 만들고, / 우리의 지각의 초점을 위협적인 자극으로 좁히며, / 우리로 하여금 상황에 직면하거나(싸움) / 그것을 피하도록(도피) 만들 것이고, / 그리고 경험을 더 강렬하게 기억하도록 만들 수도 있다 / 우리가 미래에 그 위협을 피할 수 있도록.",
                "ko_full": "예를 들어, 두려움은 우리를 매우 주의 깊게 만들고, 우리의 지각의 초점을 위협적인 자극으로 좁히고, 우리로 하여금 상황을 정면으로 대하거나(싸움) 그것을 피하도록(도망) 할 것이며, 우리로 하여금 경험을 더 강렬하게 기억하도록 (그래서 우리가 미래에 위협을 피하도록) 할 수도 있다.",
                "vocab": [
                    {"w": "attentive", "m": "주의 깊은, 집중하는", "note": "동사 attend"},
                    {"w": "stimuli", "m": "자극들 (복수형)", "note": "단수형 stimulus"},
                    {"w": "cause + O + to-V", "m": "~가 ...하게 만들다", "note": "5형식 동사"},
                    {"w": "fight or flight", "m": "투쟁 혹은 도피", "note": "진화심리학 핵심 개념"},
                    {"w": "acutely", "m": "강렬하게, 예리하게", "note": "= sharply, intensely"},
                    {"w": "so that", "m": "~하기 위하여, ~하도록", "note": "목적 접속사"}
                ],
                "teaching_points": [
                    {"tag": "4중 동사 병렬 구조 ★", "text": "fear를 공통 주어로 하여 1) makes, 2) narrows, 3) will cause, 4) and may cause가 병렬로 연결됨."},
                    {"tag": "사역동사 make", "text": "makes us very attentive: 목적격 보어로 형용사 attentive 사용 (attentively 불가)."},
                    {"tag": "상관접속사 either A or B", "text": "either to face ~ or (to) avoid ~: cause의 목적격 보어 to부정사 병렬."}
                ]
            },
            {
                "no": 5,
                "en_chunked": "Regardless of the specific ways / in which they activate our systems, / the specific emotions we possess / are thought to exist / because they have helped us (as a species) / survive challenges within our environment long ago.",
                "syntax_desc": "(Regardless of the specific ways <in which they activate our systems>) [전치사구 부사구 M], / the specific emotions <(that) we possess> [S] / are thought to exist [V: 수동태] / <because they [S] have helped [V] us [O] survive [O.C: 원형] challenges within our environment long ago>.",
                "ko_chunked": "구체적인 방식과는 관계없이 / 그것들이 우리의 체계를 활성화하는, / 우리가 소유한 특정한 감정들은 / 존재하는 것으로 생각된다 / 그것들이 우리가 (종으로서) 살아남도록 도와주었기 때문에 / 오래전 우리의 환경 내 도전들에서.",
                "ko_full": "그것들이 우리의 시스템을 활성화하는 구체적인 방식과는 관계없이, 우리가 소유한 특정한 감정은 그것들이 오래전에 우리의 환경 내에서 우리가 (종으로서) 힘든 상황에서 생존하도록 도움을 주어 왔기 때문에 존재한다고 여겨진다.",
                "vocab": [
                    {"w": "regardless of", "m": "~에 상관없이, 관계없이", "note": "= irrespective of"},
                    {"w": "possess", "m": "소유하다, 지니다", "note": "= have, hold"},
                    {"w": "survive", "m": "~에서 생존하다, 살아남다", "note": "타동사로 사용 (survive challenges)"}
                ],
                "teaching_points": [
                    {"tag": "전치사 + 관계대명사 in which", "text": "the specific ways in which they activate: 완전한 절이 뒤따르며 how로 대신할 수 없음(way how 불가)."},
                    {"tag": "help + O + 동사원형", "text": "helped us survive: 목적격 보어로 survive(원형) 사용."},
                    {"tag": "목적격 관계대명사 생략", "text": "the specific emotions 뒤에 that/which 생략 (we possess의 목적어)."}
                ]
            },
            {
                "no": 6,
                "en_chunked": "If they had not helped us / adapt and survive, / they would not have evolved with us.",
                "syntax_desc": "<If they [S] had not helped [V: 과거완료] us [O] adapt and survive [O.C 병렬]>, / they [S] / would not have evolved [V: 조동사 과거+have p.p.] (with us) [M].",
                "ko_chunked": "만약 그것들이 우리가 돕지 않았더라면 / 적응하고 생존하도록, / 그것들은 우리와 함께 진화해 오지 못했을 것이다.",
                "ko_full": "만약 그것들이 우리가 적응하고 생존하도록 도움을 주지 않았었더라면 그것들은 우리와 함께 진화해 오지 않았을 것이다.",
                "vocab": [
                    {"w": "adapt", "m": "적응하다", "note": "혼동주의: adopt (채택/입양하다)"},
                    {"w": "evolve", "m": "진화하다, 발전하다", "note": "명사 evolution"}
                ],
                "teaching_points": [
                    {"tag": "가정법 과거완료 (서술형 영작 0순위) ★★★", "text": "과거 사실의 반대: If + S + had p.p., S + would have p.p. 형태 완벽 암기 필수! '실제로는 생존을 도왔기 때문에 우리와 함께 진화해 왔다'는 직설법 사실 전달."},
                    {"tag": "adapt vs adopt 혼동 어휘", "text": "adapt(적응하다) 자리에 adopt(채택하다)가 쓰이지 않도록 어휘 문제 주의 환기."}
                ]
            }
        ]
    },
    {
        "unit": "05강 05번",
        "theme": "작은 관심이 전하는 치유와 행복의 힘 (The Healing Power of Small Attention)",
        "summary": "타인을 돕는 것은 거창한 행동이 아니라 다가가 관심을 표현하고 곁에 앉아주는 사소한 배려에서 시작되며, 이것이 상대방의 삶과 자존감을 크게 회복시킨다.",
        "logic_flow": [
            {"step": "도입 (1~2문장)", "desc": "도움의 본질: 대단한 일을 할 필요 없이 다가가 관심 보여주기"},
            {"step": "전개 (3~4문장)", "desc": "구체적 행동: 외로운 사람, 홀로 식사하는 사람 곁에 앉아주기 -> 사교적으로 변함"},
            {"step": "결론 (5~7문장)", "desc": "행복의 원천인 '관심': 지나가는 이에게 건네는 인사 한마디의 따뜻한 파급력"}
        ],
        "key_grammar": [
            "관용 표현 When it comes to -ing (~에 관해서라면)",
            "All you have to do is (to) 동사원형 (to의 생략)",
            "owe A to B (A를 B의 덕분으로 돌리다)",
            "현재분사의 명사 후치수식 (someone passing by)"
        ],
        "sentences": [
            {
                "no": 1,
                "en_chunked": "When it comes to helping out, / you don't have to do much.",
                "syntax_desc": "(When it comes to helping out) [관용 전치사구 M], / you [S] / don't have to do [V] / much [O].",
                "ko_chunked": "남을 돕는 것에 관해서라면, / 여러분은 많은 것을 할 필요가 없다.",
                "ko_full": "도움을 주는 것에 관해서라면 당신은 많은 것을 할 필요가 없다.",
                "vocab": [
                    {"w": "when it comes to -ing", "m": "~에 관해서라면", "note": "to는 전치사이므로 동명사 필수"},
                    {"w": "help out", "m": "도와주다, 거들다", "note": "구어 표현"},
                    {"w": "don't have to", "m": "~할 필요가 없다", "note": "= need not"}
                ],
                "teaching_points": [
                    {"tag": "전치사 to ★", "text": "'When it comes to helping out': to가 부정사 to가 아닌 전치사이므로 반드시 동명사 helping이 와야 함."},
                    {"tag": "반전 유도", "text": "남을 돕는 일에 대한 일반적인 심리적 부담감(거창한 봉사 등)을 덜어주며 글을 시작."}
                ]
            },
            {
                "no": 2,
                "en_chunked": "All you have to do / is come around / and show that you care.",
                "syntax_desc": "All <(that) you have to do> [S] / is [V] / (to) come around [C1] / and (to) show [C2] <that you care> [목적어 절].",
                "ko_chunked": "여러분이 해야 하는 전부(유일한 것)는 / 다가가서 / 여러분이 관심을 갖고 있음을 보여주는 것이다.",
                "ko_full": "여러분이 해야 할 것은 그저 다가가서 관심을 갖고 있다는 것을 보여 주는 것이다.",
                "vocab": [
                    {"w": "All you have to do is ~", "m": "당신이 해야 할 일은 ~뿐이다", "note": "= You only have to ~"},
                    {"w": "come around", "m": "다가오다, 찾아오다", "note": "다가가기"},
                    {"w": "care", "m": "관심을 갖다, 마음을 쓰다", "note": "애정/배려"}
                ],
                "teaching_points": [
                    {"tag": "보어 자리의 to 생략 관용 표현 ★", "text": "주어에 do가 포함된 관계사절(All that you have to do)이 올 때, be동사 뒤 보어로 to부정사의 to를 흔히 생략하고 원형(come, show)만 씀."},
                    {"tag": "핵심 주제문", "text": "글 전체의 요지를 한 문장으로 압축한 명문."}
                ]
            },
            {
                "no": 3,
                "en_chunked": "If you notice someone / who is lonely, / you could go / and sit with them.",
                "syntax_desc": "<If you [S] notice [V] someone [O] <who is lonely> [주격 관계대명사절]>, / you [S] / could go [V1] / and sit [V2] (with them) [M].",
                "ko_chunked": "만약 당신이 누군가를 알아차린다면 / 외로워하는, / 당신은 가서 / 그들과 함께 앉을 수 있다.",
                "ko_full": "외로운 사람을 알아차리면 가서 함께 앉아 있을 수 있다.",
                "vocab": [
                    {"w": "notice", "m": "알아차리다, 주목하다", "note": "= observe, perceive"},
                    {"w": "lonely", "m": "외로운", "note": "명사 loneliness"}
                ],
                "teaching_points": [
                    {"tag": "구체적 실천 1", "text": "외로운 사람에게 다가가 '함께 앉아주는 것(sit with them)'이 곧 관심을 표현하는 구체적 방법."}
                ]
            },
            {
                "no": 4,
                "en_chunked": "If you work with someone / who eats lunch all by themselves, / and you go and sit down with them, / they will begin to be more social / after a while, / and they will owe it all to you.",
                "syntax_desc": "<If you work with someone <who eats lunch all by themselves>, and you go and sit down with them>, / they [S] / will begin to be [V] more social [C] (after a while) [M], / and they [S] / will owe [V] it all [O] (to you) [M].",
                "ko_chunked": "만약 당신이 누군가와 함께 일하고 / 완전히 혼자서 점심을 먹는, / 그리고 당신이 다가가 그들과 함께 앉는다면, / 그들은 더 사교적으로 변하기 시작할 것이다 / 얼마 지나지 않아, / 그리고 그들은 이 모든 것을 당신 덕분으로 여길 것이다.",
                "ko_full": "혼자서 점심을 먹는 사람과 함께 일한다면, 그리고 그 사람에게 다가가서 함께 앉는다면, 얼마 지나지 않아 그 사람은 더 사교적으로 변하기 시작할 것이고, 이 모든 것을 당신 덕분이라고 할 것이다.",
                "vocab": [
                    {"w": "all by themselves", "m": "완전히 혼자서, 홀로", "note": "= alone, on their own"},
                    {"w": "social", "m": "사교적인, 어울리기 좋아하는", "note": "반의어 antisocial"},
                    {"w": "after a while", "m": "얼마 후, 잠시 뒤", "note": "시간 부사구"},
                    {"w": "owe A to B", "m": "A를 B의 덕분으로 돌리다", "note": "A is attributed to B"}
                ],
                "teaching_points": [
                    {"tag": "owe A to B 핵심 어휘 구문 ★", "text": "'they will owe it all to you': owe [목적어 it all] to [대상 you]. '이 모든 긍정적 변화를 당신 덕택으로 돌리다'."},
                    {"tag": "단수 대명사 them/themselves", "text": "someone(단수 부정대명사)을 성별 구분 없이 지칭할 때 단수 취급 대명사로 they/them/themselves를 쓰는 현대 영어 용법."}
                ]
            },
            {
                "no": 5,
                "en_chunked": "A person's happiness / comes from attention.",
                "syntax_desc": "A person's happiness [S] / comes [V] / (from attention) [전치사구 M].",
                "ko_chunked": "한 사람의 행복은 / 관심으로부터 나온다.",
                "ko_full": "한 사람의 행복은 관심에서 비롯된다.",
                "vocab": [
                    {"w": "come from", "m": "~에서 비롯되다/나오다", "note": "= stem from, originate from"},
                    {"w": "attention", "m": "관심, 주목, 배려", "note": "동사 attend"}
                ],
                "teaching_points": [
                    {"tag": "글의 핵심 요지문 (주제문) ★", "text": "짧고 강렬한 본 지문의 주제문! 빈칸 추론 문제 1순위 타겟('attention')."}
                ]
            },
            {
                "no": 6,
                "en_chunked": "There are too many people / out in the world / who feel like / everyone has forgotten them / or ignored them.",
                "syntax_desc": "There are [V] / too many people [S] (out in the world) [M] / <who feel like <everyone [S] has forgotten [V1] them [O] or ignored [V2] them [O]>> [주격 관계대명사절].",
                "ko_chunked": "너무나 많은 사람들이 존재한다 / 세상에는 / ~라고 느끼는 / 모든 사람이 자신들을 잊어버렸거나 / 또는 자신들을 무시했다고.",
                "ko_full": "세상에는 모든 이가 자신을 잊었거나 무시한다고 느끼는 사람들이 너무 많다.",
                "vocab": [
                    {"w": "feel like + 절", "m": "~인 것처럼 느끼다", "note": "접속사적 like"},
                    {"w": "forget", "m": "잊다 (과거분사 forgotten)", "note": "현재완료 병렬"},
                    {"w": "ignore", "m": "무시하다", "note": "= neglect, overlook"}
                ],
                "teaching_points": [
                    {"tag": "선행사와 관계대명사의 분리", "text": "선행사 people과 관계대명사 who 사이에 부사구 'out in the world'가 끼어있음에 유의."},
                    {"tag": "현재완료 병렬", "text": "has forgotten [V1] them or (has) ignored [V2] them."}
                ]
            },
            {
                "no": 7,
                "en_chunked": "Even if you say hi / to someone passing by, / they will begin to feel better / about themselves, / like someone cares.",
                "syntax_desc": "<Even if you [S] say hi [V] (to someone <passing by>) [M]>, / they [S] / will begin to feel [V] better [C] (about themselves) [M], / (like someone cares) [부사절 M].",
                "ko_chunked": "비록 당신이 인사만 건네더라도 / 지나가는 누군가에게, / 그들은 기분이 더 좋아지기 시작할 것이다 / 자기 자신에 대해, / 마치 누군가가 관심을 가져주는 것처럼.",
                "ko_full": "지나가는 사람들에게 인사만 건네도, 누군가 (그들에게) 관심을 가져 주는 것같이, 그들은 자기 자신에 대해 기분이 좋아지기 시작할 것이다.",
                "vocab": [
                    {"w": "even if", "m": "비록 ~일지라도, ~하더라도", "note": "양보 접속사"},
                    {"w": "pass by", "m": "지나가다", "note": "현재분사 passing by (someone 수식)"},
                    {"w": "feel better about oneself", "m": "자신에 대해 기분이 나아지다", "note": "자존감 회복"}
                ],
                "teaching_points": [
                    {"tag": "현재분사 수식", "text": "someone passing by: someone과 pass 사이의 능동 진행 관계를 나타내는 현재분사 후치수식."},
                    {"tag": "재귀대명사 themselves", "text": "주어 they와 목적어가 동일한 대상이므로 themselves 사용."},
                    {"tag": "수미상관적 결론", "text": "1~2문장의 '작은 도움'이 마지막 문장에서 '지나가는 이에게 안부 인사 건네기(say hi)'로 구체화되어 마무리됨."}
                ]
            }
        ]
    },
    {
        "unit": "06강 04번",
        "theme": "윤작(Crop Rotation)의 원리와 지속 가능한 농업 (The Principle and Sustainability of Crop Rotation)",
        "summary": "밭마다 매년 심는 작물의 위치를 순서대로 순환시키는 윤작은 토양의 영양분을 보존하고 건강을 유지함으로써 지속 가능한 농업을 가능케 한다.",
        "logic_flow": [
            {"step": "도입 (1문장)", "desc": "윤작(Crop rotation)의 개념 정의: 정해진 순서에 따라 작물을 바꾸어 재배하는 과정"},
            {"step": "전개 (2~5문장)", "desc": "3개의 밭과 3가지 작물(당근, 콩, 토마토)을 활용한 4개년 순환 방식의 구체적 예시"},
            {"step": "결론 (6~7문장)", "desc": "윤작의 이점: 각 작물이 다음 작물을 위해 흙을 비옥하게 하여 지속 가능한 농업 실현"}
        ],
        "key_grammar": [
            "관계대명사절 이중 수식 (the process in which farmers change the crops [that] they grow...)",
            "시간의 부사절과 미래 시제 (The next year, green beans will be...)",
            "Each + 단수명사 + 단수동사 (Each crop enriches the soil...)",
            "2형식 상태유지동사 (stay + 형용사: stays healthy)"
        ],
        "sentences": [
            {
                "no": 1,
                "en_chunked": "Crop rotation is the process / in which farmers change the crops / they grow in their fields / in a special order.",
                "syntax_desc": "Crop rotation [S] / is [V] / the process [C] / <in which farmers [S] change [V] the crops <(that) they grow in their fields> [O] (in a special order) [M]> [관계사절].",
                "ko_chunked": "윤작은 과정이다 / 농부들이 작물을 바꾸는 / 자신들의 밭에서 재배하는 / 특별한 순서로.",
                "ko_full": "윤작은 농부가 자신의 밭에서 재배하는 작물을 특별한 순서로 바꾸는 과정이다.",
                "vocab": [
                    {"w": "crop rotation", "m": "윤작, 돌려짓기", "note": "농업 용어"},
                    {"w": "process", "m": "과정, 절차", "note": "선행사"},
                    {"w": "in a special order", "m": "특별한(정해진) 순서로", "note": "순차적 순환"}
                ],
                "teaching_points": [
                    {"tag": "전치사 + 관계대명사 in which ★", "text": "in which 뒤에 완전한 문장이 이어짐 (where로 전환 가능). which만 단독으로 쓰이지 않도록 주의."},
                    {"tag": "관계사절 이중 중첩", "text": "the process [in which ...] 안에 the crops를 수식하는 목적격 관계대명사절 [(that) they grow]이 포함된 구조 분석 지도."}
                ]
            },
            {
                "no": 2,
                "en_chunked": "For example, / if a farmer has three fields, / he or she may grow carrots / in the first field, / green beans in the second, / and tomatoes in the third.",
                "syntax_desc": "(For example) [M], / <if a farmer [S] has [V] three fields [O]>, / he or she [S] / may grow [V] / carrots [O1] (in the first field) / , green beans [O2] (in the second) [생략: field] / , and tomatoes [O3] (in the third) [생략: field].",
                "ko_chunked": "예를 들어, / 만약 어떤 농부가 세 개의 밭을 가지고 있다면, / 그 농부는 당근을 기를 수 있다 / 첫 번째 밭에서는, / 두 번째 밭에서는 녹색 콩을, / 그리고 세 번째 밭에서는 토마토를.",
                "ko_full": "예를 들어, 만약 한 농부가 세 개의 밭을 가지고 있다면, 그 사람은 첫 번째 밭에는 당근을, 두 번째 밭에는 녹색 콩을, 세 번째 밭에는 토마토를 재배할 수 있다.",
                "vocab": [
                    {"w": "field", "m": "밭, 들판, 분야", "note": "농경지"},
                    {"w": "green bean", "m": "녹색 콩, 껍질콩", "note": "질소 고정 작물"}
                ],
                "teaching_points": [
                    {"tag": "목적어 및 장소 부사구의 반복 생략", "text": "may grow [carrots in the 1st field], [(may grow) green beans in the 2nd (field)], and [(may grow) tomatoes in the 3rd (field)]의 대등 생략 구조."}
                ]
            },
            {
                "no": 3,
                "en_chunked": "The next year, / green beans will be in the first field, / tomatoes in the second field, / and carrots will be in the third.",
                "syntax_desc": "(The next year) [M], / green beans [S1] / will be [V1] (in the first field), / tomatoes [S2] (will be) [V2 생략] (in the second field), / and carrots [S3] / will be [V3] (in the third) [field 생략].",
                "ko_chunked": "그다음 해에는, / 녹색 콩이 첫 번째 밭에 있게 될 것이고, / 토마토가 두 번째 밭에, / 그리고 당근이 세 번째 밭에 있게 될 것이다.",
                "ko_full": "그다음 해에 녹색 콩이 첫 번째 밭에, 토마토가 두 번째 밭에, 당근이 세 번째 밭에 있게 될 것이다.",
                "vocab": [
                    {"w": "the next year", "m": "그다음 해, 이듬해", "note": "시간 경과 부사구"}
                ],
                "teaching_points": [
                    {"tag": "자리 이동 도식화", "text": "1년차: [1번] 당근 -> [2번] 콩 -> [3번] 토마토\n2년차: [1번] 콩 -> [2번] 토마토 -> [3번] 당근. 칠판에 표로 그려서 한 칸씩 밀리는 순환 구조를 보여줄 것."}
                ]
            },
            {
                "no": 4,
                "en_chunked": "In year three, / the crops will rotate again.",
                "syntax_desc": "(In year three) [M], / the crops [S] / will rotate [V] / (again) [M].",
                "ko_chunked": "3년 차에는, / 작물들이 다시 회전할 것이다.",
                "ko_full": "3년 차에 작물은 다시 순환할 것이다.",
                "vocab": [
                    {"w": "rotate", "m": "회전하다, 순환하다", "note": "명사 rotation"}
                ],
                "teaching_points": [
                    {"tag": "동사 rotate의 의미", "text": "여기서 rotate는 '작물의 재배 위치를 한 칸씩 이동하여 순환하다'는 자동사로 쓰임."}
                ]
            },
            {
                "no": 5,
                "en_chunked": "By the fourth year, / the crops will go back / to their original order.",
                "syntax_desc": "(By the fourth year) [M], / the crops [S] / will go back [V] / (to their original order) [전치사구 M].",
                "ko_chunked": "4년째에 이르면, / 작물들은 되돌아갈 것이다 / 원래의 순서로.",
                "ko_full": "4년째에 이르면 작물은 원래의 순서로 되돌아갈 것이다.",
                "vocab": [
                    {"w": "by the fourth year", "m": "4년째에 이르러서는", "note": "기한/도달의 by"},
                    {"w": "go back to", "m": "~로 되돌아가다", "note": "= return to"},
                    {"w": "original order", "m": "원래의 순서", "note": "1년 차 상태"}
                ],
                "teaching_points": [
                    {"tag": "한 사이클의 완성", "text": "총 3가지 작물이므로 3년간 순환한 뒤 4년째에는 다시 1년차의 원래 위치로 복귀(1사이클 완성)."}
                ]
            },
            {
                "no": 6,
                "en_chunked": "Each crop / enriches the soil / for the next crop.",
                "syntax_desc": "Each crop [S: 단수] / enriches [V: 3인칭 단수] / the soil [O] / (for the next crop) [전치사구 M].",
                "ko_chunked": "각 작물은 / 토양을 비옥하게 만든다 / 다음 작물을 위하여.",
                "ko_full": "각각의 작물은 다음 작물을 위한 토양을 비옥하게 한다.",
                "vocab": [
                    {"w": "each + 단수명사", "m": "각각의 ~", "note": "단수 취급"},
                    {"w": "enrich", "m": "비옥하게 하다, 풍요롭게 하다", "note": "= fertilize (en + rich)"},
                    {"w": "soil", "m": "흙, 토양", "note": "= earth, ground"}
                ],
                "teaching_points": [
                    {"tag": "수일치 주의 ★", "text": "Each crop은 단수 주어이므로 동사도 3인칭 단수형 'enriches'가 됨 (enrich 오답)."},
                    {"tag": "과학적 원리 보충", "text": "예를 들어 콩과 식물은 질소를 고정하여 토양을 비옥하게 하고, 당근은 깊은 뿌리로 흙을 부드럽게 하는 등의 상호보완적 원리 설명."}
                ]
            },
            {
                "no": 7,
                "en_chunked": "This type of farming is sustainable / because the soil stays healthy.",
                "syntax_desc": "This type of farming [S] / is [V] / sustainable [C] / <because the soil [S] stays [V: 2형식 상태유지] healthy [C: 형용사]>.",
                "ko_chunked": "이러한 유형의 농업은 지속 가능하다 / 토양이 건강하게 유지되기 때문에.",
                "ko_full": "이 유형의 농작은 토양이 건강하게 유지되기 때문에 지속 가능하다.",
                "vocab": [
                    {"w": "sustainable", "m": "지속 가능한, 환경 친화적인", "note": "명사 sustainability"},
                    {"w": "stay + 형용사", "m": "~한 상태를 유지하다", "note": "2형식 감각/상태 동사"}
                ],
                "teaching_points": [
                    {"tag": "핵심 어휘 sustainable ★", "text": "지속 가능한(sustainable)은 수능/내신의 핵심 테마 단어. 단일 작물 연작(monoculture) 시 지력 소모 문제를 방지."},
                    {"tag": "2형식 stay + 형용사 보어", "text": "stays healthy에서 보어로 형용사 healthy가 쓰여야 함 (healthily 오답 주의)."}
                ]
            }
        ]
    },
    {
        "unit": "06강 05번",
        "theme": "구강 건강이 전신 건강에 미치는 지대한 영향 (The Mouth as the Gateway to Bodily Health)",
        "summary": "입은 음식과 공기뿐 아니라 유해 미생물이 전신으로 통하는 관문이며, 구강 질환은 단순한 부분적 문제가 아니라 전신 질환을 초래하는 '빙산의 일각'이다.",
        "logic_flow": [
            {"step": "도입 (1~2문장)", "desc": "신체 관문으로서의 입: 모든 물질이 통과하며, 건강한 입은 폐와 혈류를 보호함"},
            {"step": "전개 (3~4문장)", "desc": "평생에 걸친 구강 건강의 영향 및 '빙산의 일각' 비유 (신체 다른 부위 상태의 반영)"},
            {"step": "결론 (5~6문장)", "desc": "불건강한 입의 미생물이 혈류를 타고 온몸으로 퍼져 심각한 전신 질환 유발"}
        ],
        "key_grammar": [
            "관계대명사 what절 (get what it needs, What happens in the mouth is...)",
            "prevent A from -ing (prevent harmful microorganisms from entering...)",
            "타동사 enter (전치사 into 없이 목적어 직결)",
            "분사구문 (posing serious health risks)"
        ],
        "sentences": [
            {
                "no": 1,
                "en_chunked": "Nearly everything has to go / through your mouth / to get to the rest of you, / from food and air / to bacteria and viruses.",
                "syntax_desc": "Nearly everything [S: 단수] / has to go [V] / (through your mouth) [M] / (to get to the rest of you) [부사적 용법 목정 M], / (from food and air to bacteria and viruses) [M].",
                "ko_chunked": "거의 모든 것이 통과해야 한다 / 당신의 입을 / 당신의 나머지 부분(몸)에 도달하기 위하여, / 음식과 공기에서부터 / 박테리아와 바이러스에 이르기까지.",
                "ko_full": "음식과 공기에서부터 박테리아와 바이러스까지 거의 모든 것이 여러분의 나머지 부분에 도달하기 위해 여러분의 입을 거쳐야 한다.",
                "vocab": [
                    {"w": "go through", "m": "~을 통과하다, 거치다", "note": "= pass through"},
                    {"w": "the rest of", "m": "~의 나머지", "note": "신체 나머지 부위"},
                    {"w": "from A to B", "m": "A에서 B까지", "note": "범위 확장"}
                ],
                "teaching_points": [
                    {"tag": "부정대명사 수일치", "text": "Nearly everything은 단수 취급하므로 have to가 아닌 'has to go'가 쓰임."},
                    {"tag": "신체의 관문", "text": "유익한 것(음식, 공기)뿐 아니라 유해한 것(세균, 바이러스)까지 모두 입을 통과한다는 입의 관문적 특성 제시."}
                ]
            },
            {
                "no": 2,
                "en_chunked": "A healthy mouth can help / your body get what it needs / and prevent it from harm ─ / with adequate space for air to travel / to your lungs, / and healthy teeth and gums / that prevent harmful microorganisms / from entering your bloodstream.",
                "syntax_desc": "A healthy mouth [S] / can help [V] / your body [O] / get what it needs [O.C1] / and prevent it from harm [O.C2] ─ (with adequate space <for air [의미상S] to travel [to부정사] to your lungs>, and healthy teeth and gums <that prevent harmful microorganisms from entering your bloodstream> [주격관계사절]) [부대상황 M].",
                "ko_chunked": "건강한 입은 도울 수 있다 / 당신의 몸이 필요한 것을 얻도록 / 그리고 그것을 해로움으로부터 막도록 ─ / 공기가 이동할 적절한 공간과 함께 / 당신의 폐로, / 그리고 건강한 치아와 잇몸과 함께 / 해로운 미생물들을 막아주는 / 당신의 혈류로 들어가는 것으로부터.",
                "ko_full": "건강한 입은 공기가 폐로 이동할 수 있는 적당한 공간, 그리고 해로운 미생물이 혈류로 들어가는 것을 막는 건강한 치아와 잇몸으로 여러분의 몸이 필요한 것을 얻고, 피해로부터 몸을 지키도록 도와줄 수 있다.",
                "vocab": [
                    {"w": "adequate", "m": "적절한, 충분한", "note": "= sufficient, appropriate"},
                    {"w": "prevent A from -ing", "m": "A가 ~하는 것을 막다/예방하다", "note": "= stop / keep / hinder A from -ing"},
                    {"w": "gum", "m": "잇몸", "note": "치은"},
                    {"w": "microorganism", "m": "미생물", "note": "micro + organism"},
                    {"w": "bloodstream", "m": "혈류, 혈액 순환계", "note": "온몸으로 퍼지는 통로"}
                ],
                "teaching_points": [
                    {"tag": "help의 목적격 보어 병렬", "text": "help [your body] 1) get what it needs and 2) prevent it from harm. get과 prevent가 원형으로 병렬."},
                    {"tag": "prevent A from -ing 핵심 구문 ★★★", "text": "내신/수능 절대 빈출 구문! prevent [harmful microorganisms] from [entering]. entering 자리에 to enter를 쓰지 않도록 주의."},
                    {"tag": "to부정사의 의미상 주어", "text": "adequate space [for air] to travel: for air가 to travel의 의미상 주어."}
                ]
            },
            {
                "no": 3,
                "en_chunked": "From the moment you are created, / oral health affects / every aspect of your life.",
                "syntax_desc": "(From the moment <(when) you are created>) [시간 부사구 M], / oral health [S] / affects [V: 타동사] / every aspect of your life [O].",
                "ko_chunked": "당신이 만들어지는(태어나는) 순간부터, / 구강 건강은 영향을 미친다 / 당신 삶의 모든 측면에.",
                "ko_full": "여러분이 생겨난 순간부터 구강 건강은 여러분의 삶의 모든 측면에 영향을 미친다.",
                "vocab": [
                    {"w": "oral health", "m": "구강 건강", "note": "치아, 잇몸 등 입의 건강"},
                    {"w": "affect", "m": "~에 영향을 미치다", "note": "타동사 (= have an effect on)"},
                    {"w": "aspect", "m": "측면, 양상", "note": "= facet, dimension"}
                ],
                "teaching_points": [
                    {"tag": "관계부사 생략", "text": "From the moment 뒤에 관계부사 when 또는 that이 생략됨."},
                    {"tag": "affect vs effect", "text": "동사 affect는 타동사로 전치사(on 등) 없이 목적어 every aspect를 취함 (effect는 주로 명사)."}
                ]
            },
            {
                "no": 4,
                "en_chunked": "What happens in the mouth / is usually just the tip of the iceberg / and a reflection / of what is happening / in other parts of the body.",
                "syntax_desc": "What happens in the mouth [S: 명사절 단수] / is [V] / (usually) just the tip of the iceberg [C1] / and a reflection [C2] (of <what is happening in other parts of the body> [명사절]).",
                "ko_chunked": "입안에서 일어나는 일은 / 대개 빙산의 일각일 뿐이다 / 그리고 반영이다 / 일어나고 있는 일의 / 신체의 다른 부분들에서.",
                "ko_full": "입안에서 일어나는 일은 대개 빙산의 일각일 뿐이며 신체의 다른 부분에서 일어나고 있는 일의 반영이다.",
                "vocab": [
                    {"w": "the tip of the iceberg", "m": "빙산의 일각, 극히 일부", "note": "표면적 현상에 불과함"},
                    {"w": "reflection", "m": "반영, 반사, 심사숙고", "note": "동사 reflect"},
                    {"w": "what happens", "m": "일어나는 일", "note": "관계대명사 what절"}
                ],
                "teaching_points": [
                    {"tag": "관계대명사 what절 주어", "text": "What happens in the mouth가 전체 문장의 주어이며, 단수 취급하므로 본동사는 'is'가 옴."},
                    {"tag": "함축 의미 추론 1순위 ★", "text": "'the tip of the iceberg(빙산의 일각)'의 의미: 구강 질환은 단지 입만의 문제가 아니라, 보이지 않는 몸 전체의 건강 이상이 겉으로 드러난 작은 신호일 뿐이라는 점을 강조."}
                ]
            },
            {
                "no": 5,
                "en_chunked": "Poor oral health / can be a cause of a disease / that affects the entire body.",
                "syntax_desc": "Poor oral health [S] / can be [V] / a cause of a disease [C] / <that affects the entire body> [주격 관계대명사절].",
                "ko_chunked": "나쁜 구강 건강은 / 질병의 원인이 될 수 있다 / 몸 전체에 영향을 미치는.",
                "ko_full": "나쁜 구강 건강은 전체 몸에 영향을 끼치는 질병의 원인이 될 수 있다.",
                "vocab": [
                    {"w": "poor", "m": "나쁜, 불량한, 가난한", "note": "건강 상태가 좋지 않은"},
                    {"w": "entire", "m": "전체의, 온전한", "note": "= whole, complete"}
                ],
                "teaching_points": [
                    {"tag": "주격 관계대명사 수일치", "text": "선행사가 a disease(단수)이므로 that 절의 동사도 affects(단수)가 됨."},
                    {"tag": "인과관계", "text": "구강 질환(원인) -> 전신 질환(결과)으로의 연결."}
                ]
            },
            {
                "no": 6,
                "en_chunked": "The microorganisms in an unhealthy mouth / can enter the bloodstream / and travel anywhere in the body, / posing serious health risks.",
                "syntax_desc": "The microorganisms (in an unhealthy mouth) [S] / can enter [V1: 타동사] the bloodstream [O] / and travel [V2] (anywhere in the body) [M], / <posing serious health risks> [분사구문].",
                "ko_chunked": "건강하지 않은 입안의 미생물들은 / 혈류로 들어갈 수 있고 / 신체 어느 곳이든 이동할 수 있다, / 심각한 건강상의 위험을 초래하면서.",
                "ko_full": "건강하지 않은 입안의 미생물은 혈류로 들어가고 신체의 어느 곳이든 이동하여 심각한 건강상의 위험을 초래할 수 있다.",
                "vocab": [
                    {"w": "enter", "m": "~로 들어가다", "note": "타동사이므로 enter into 불가"},
                    {"w": "pose a risk", "m": "위험을 초래하다/제기하다", "note": "= cause / present a danger"}
                ],
                "teaching_points": [
                    {"tag": "타동사 enter 주의 ★", "text": "enter는 완전타동사이므로 'enter into the bloodstream'처럼 전치사 into를 쓰면 어법상 오답!"},
                    {"tag": "조동사 can 뒤의 병렬", "text": "can enter [V1] ... and (can) travel [V2]."},
                    {"tag": "능동 분사구문 ★", "text": "posing serious health risks: 앞 절의 내용이 결과를 초래하는 능동 분사구문 (= and pose / and they pose)."}
                ]
            }
        ]
    }
]

def generate_html_content() -> str:
    """Professional, high-density printable HTML layout for teachers."""
    
    html = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<title>2026 올림포스 기출 고1 영어 해석 강의 교안 (교사용)</title>
<link rel="stylesheet" href="english_teacher_guide.css">
</head>
<body>
"""

    SPLITS = {
        "03강 04번": [4, 4],
        "03강 05번": [4, 4, 3],
        "04강 04번": [4, 3],
        "04강 05번": [5, 4],
        "05강 04번": [3, 3],
        "05강 05번": [4, 3],
        "06강 04번": [4, 3],
        "06강 05번": [3, 3],
    }

    total_pages = sum(len(v) for v in SPLITS.values())
    page_counter = 1

    for p in PASSAGES:
        unit = p["unit"]
        chunk_sizes = SPLITS[unit]
        sentences = p["sentences"]
        
        start_idx = 0
        splits = []
        for sz in chunk_sizes:
            splits.append(sentences[start_idx:start_idx + sz])
            start_idx += sz

        num_parts = len(splits)

        for part_idx, part_sents in enumerate(splits, start=1):
            is_first_part = (part_idx == 1)

            html += f"""
<div class="page">
  <div class="doc-header">
    <div class="series-title">2026 올림포스 전국연합 학력평가 기출문제 고1 [영어]</div>
    <div class="doc-type-badge">교사용 심층 강의 교안 (Teacher's Guide)</div>
  </div>
"""

            if is_first_part:
                html += f"""
  <div class="passage-banner">
    <div class="banner-top">
      <span class="unit-tag">{p["unit"]}</span>
      <span class="passage-title">{p["theme"]} (1/{num_parts})</span>
    </div>
    <div class="passage-summary"><strong>[핵심 요지]</strong> {p["summary"]}</div>
    <div class="logic-flow-box">
"""
                for lf in p["logic_flow"]:
                    html += f"""
      <div class="flow-step">
        <strong>{lf["step"]}</strong>
        <span>{lf["desc"]}</span>
      </div>
"""
                html += """
    </div>
  </div>
"""
            else:
                html += f"""
  <div class="passage-banner compact">
    <div class="banner-top">
      <span class="unit-tag">{p["unit"]}</span>
      <span class="passage-title">{p["theme"]} ({part_idx}/{num_parts} 이어짐)</span>
    </div>
  </div>
"""

            html += """
  <div class="sentences-container">
"""

            for s in part_sents:
                chunked_en_html = s["en_chunked"].replace(" / ", '<span class="slash"> / </span>')
                chunked_ko_html = s["ko_chunked"].replace(" / ", '<span class="slash"> / </span>')

                vocab_html = ""
                for v in s["vocab"]:
                    vocab_html += f"""
            <li class="vocab-item">
              <span class="vocab-word">{v["w"]}</span>: <span class="vocab-meaning">{v["m"]}</span>
              {f'<span class="vocab-note">({v["note"]})</span>' if v.get("note") else ''}
            </li>
"""

                tips_html = ""
                for tp in s["teaching_points"]:
                    tag_class = "grammar" if "어법" in tp["tag"] or "구문" in tp["tag"] else ("topic" if "주제" in tp["tag"] else "")
                    tips_html += f"""
            <div class="tip-item">
              <span class="tip-tag {tag_class}">{tp["tag"]}</span>
              <span>{tp["text"]}</span>
            </div>
"""

                syntax_clean = s["syntax_desc"].replace("<", "&lt;").replace(">", "&gt;")

                html += f"""
    <div class="sentence-card">
      <div class="card-header">
        <span class="num-badge">{s["no"]}</span>
        <span class="syntax-summary"><strong>구문:</strong> {syntax_clean}</span>
      </div>
      <div class="card-body">
        <div class="chunked-en">{chunked_en_html}</div>
        <div class="chunked-ko">{chunked_ko_html}</div>
        <div class="full-ko"><strong>[완역]</strong> {s["ko_full"]}</div>

        <div class="card-bottom-grid">
          <div class="vocab-panel">
            <div class="panel-title">📚 핵심 어휘 & 표현</div>
            <ul class="vocab-list">
              {vocab_html}
            </ul>
          </div>
          <div class="teaching-panel">
            <div class="panel-title">💡 Teacher's Point (강의 및 출제 포인트)</div>
            {tips_html}
          </div>
        </div>
      </div>
    </div>
"""

            html += f"""
  </div>

  <div class="page-footer">
    <span>올림포스 영어해석 강의자료 · {p["unit"]}</span>
    <span>Page {page_counter} / {total_pages}</span>
  </div>
</div>
"""
            page_counter += 1

    html += """
</body>
</html>
"""
    return html

def build_pdf():
    json_path = BASE_DIR / "data" / "english_lecture_03_06.json"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(PASSAGES, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"📦 JSON 데이터셋 저장 완료: {json_path}")

    print("🚀 HTML 강의 교안 생성 중...")
    html_content = generate_html_content()
    OUTPUT_HTML_PATH.write_text(html_content, encoding="utf-8")
    print(f"✅ HTML 작성 완료: {OUTPUT_HTML_PATH}")

    # Find Chrome
    chrome_path = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not os.path.exists(chrome_path):
        import shutil
        chrome_path = shutil.which("google-chrome") or shutil.which("chromium")
        if not chrome_path:
            raise FileNotFoundError("Google Chrome 실행 파일을 찾을 수 없습니다.")

    print(f"🖨️ Headless Chrome({chrome_path})을 사용하여 PDF 렌더링 시작...")
    cmd = [
        chrome_path,
        "--headless",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=6000",
        f"--print-to-pdf={OUTPUT_PDF_PATH}",
        f"file://{OUTPUT_HTML_PATH.resolve()}"
    ]

    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print(f"❌ PDF 생성 실패: {res.stderr}", file=sys.stderr)
        sys.exit(1)

    if not OUTPUT_PDF_PATH.exists():
        print(f"❌ 산출물 파일이 생성되지 않았습니다: {OUTPUT_PDF_PATH}", file=sys.stderr)
        sys.exit(1)

    size_mb = OUTPUT_PDF_PATH.stat().st_size / (1024 * 1024)
    print(f"🎉 교사용 강의자료 PDF 빌드 성공!")
    print(f"📍 파일 위치: {OUTPUT_PDF_PATH}")
    print(f"📦 파일 크기: {size_mb:.2f} MB")

if __name__ == "__main__":
    build_pdf()
