<p align="center"><img src="assets/hero.ko.png" alt="파이썬 스크립트로 만든 과학 표지 그림 10장, 장당 14초 이하" width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/Blender-5.2%20%7C%205.3-e76624?style=flat-square" alt="Blender 5.2, 5.3">
  <img src="https://img.shields.io/badge/smoke_renders-20%2F20_passing-00a888?style=flat-square" alt="스모크 렌더 통과">
  <img src="https://img.shields.io/badge/assets-none_downloaded-338ced?style=flat-square" alt="내려받은 자료 없음">
</p>

<h1 align="center">🔬 과학 표지 10장을 장당 5~14초에<br>파이썬 스크립트 하나로 그려요.</h1>

<h3 align="center">저널 표지·그래피컬 초록 스타일의 절차적 Blender 5 장면 10개와, 새 표지를 만드는 Claude Code 스킬이에요.<br>추정이 아니라 한 대의 PC에서 1600px, 64샘플로 직접 잰 값이에요.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>⏱️ 8.6초</h2><b>렌더 시간 중앙값</b><br><sub>5.4초~14.4초, Cycles + OptiX, 긴 변 1600px</sub></td>
<td align="center" width="33%"><h2>🧱 914줄</h2><b>장면 10개 전체</b><br><sub>공용 도우미 306줄은 따로예요</sub></td>
<td align="center" width="33%"><h2>✅ 20 / 20</h2><b>초소형 렌더 검사 통과</b><br><sub>장면 10개 x Blender 5.2.4, 5.3.0</sub></td>
</tr></table>

<p align="center"><a href="#-설치">🚀 설치</a> · <a href="#-결과">📊 결과</a> · <a href="#%EF%B8%8F-동작-방식">⚙️ 동작 방식</a> · <a href="#%EF%B8%8F-나만의-표지-만들기">🛠️ 직접 만들기</a> · <a href="README.md">🇺🇸 English</a></p>

<p align="center"><img src="assets/results.ko.png" alt="표지별 렌더 시간, 코드 줄 수, 인스턴스 수" width="100%"></p>

> [!NOTE]
> 이 그림들은 **표지 스타일 콘셉트**, 즉 과학 아이디어를 상상해서 그린 일러스트예요. 실제 저널 표지가 아니고, 저널 이름이나 로고도 없고, 논문 그림을 베끼지도 않았어요. 장면의 영감이 된 논문은 DOI와 함께 [covers/CONCEPTS.md](covers/CONCEPTS.md)에 적어 뒀어요.

<p align="center"><img src="assets/flow.gif" alt="scene.py를 입력하고 blender 명령을 실행하면 완성된 표지가 나타나요" width="88%"></p>

## 🌱 처음이라면

과학 저널은 표지에 빛나는 결정, 원자, 유리 실험 기구 같은 눈길 끄는 그림을 실어요. 3D 편집기에서 손으로 만들면 몇 시간이 걸려요. 여기서는 그림 하나가 짧은 파이썬 스크립트예요. 원자가 어디 있는지, 빛이 얼마나 밝은지를 숫자로 적으면 무료 3D 프로그램인 블렌더가 그려 줘요. 완성된 장면 10개와 새 표지를 만들 때 쓰는 도우미 스킬이 들어 있어요. 보기 좋은 과학 일러스트가 필요한 연구자·학생·디자이너에게 맞아요. 맨 위의 "8.6 s"는 그래픽 카드 한 장이 스크립트에서 완성된 표지 그림 한 장을 그리는 데 걸린 보통 시간이에요.

## 전후 비교

<p align="center"><img src="assets/before-after.ko.png" alt="전후 비교" width="100%"></p>

왼쪽은 입력의 전부인 파이썬 장면 파일이에요. 오른쪽은 그 파일로 `blender -b`가 렌더한 표지예요(저해상도 CPU 시험 렌더). `python analysis/before_after.py --blender <blender 경로>`로 다시 만들어요.

## 🤔 왜 만들었나요

논문 표지 같은 그림을 손으로 만들면 3D 편집기에서 몇 시간이 걸려요. 이 스크립트들은 원자·결합·유리·빛줄기·카메라를 숫자로 만들어서, 그림을 다시 만들 수 있고 diff로 비교할 수 있고 한 줄만 고쳐도 바뀌어요. 장면 하나는 공용 도우미 모듈 위에 얹은 60~140줄짜리 파이썬이에요.

| 장면 | 보여 주는 것 | 실제 구조 데이터 |
|---|---|---|
| `01_perovskite_supercrystal` | CsPbBr3 나노결정 배열을 지나가는 집단 발광 파동 | COD 1533063 |
| `02_ceria_nanozyme` | 빛나는 Ce3+ 빈자리가 있는 CeO2 입자와 다가오는 H2O2 | COD 9009008 |
| `03_zno_magnetic_polaron` | 겹치는 폴라론이 ZnO 안의 Co 스핀을 한 방향으로 정렬 | COD 9008877 |
| `04_electrochromic_wo3` | Li+가 WO3 그물과 창문을 파랗게 바꿈 | COD 1528915를 단순화 |
| `05_twisted_bilayer_graphene` | 모아레 무늬, AA 자리가 빛남 | 교과서 값 |
| `06_magnetron_sputtering` | 진공 챔버 안 플라즈마 고리 | 없음 |
| `07_mof_co2_capture` | MOF-5로 소용돌이쳐 들어가는 CO2 | COD 1516287 (파일 포함) |
| `08_sodium_cathode_p2` | 갈라진 P2 산화물 판과 분출하는 Na+ | COD 4002260 (파일 포함) |
| `09_gaa_nanosheet_transistor` | 층별로 터지듯 분해된 게이트올어라운드 트랜지스터 | 공개 비율 |
| `10_glassware_still_life` | 색 액체가 든 실험 유리기구 | 없음 |

## 🚀 설치

<p align="center"><img src="assets/terminal.gif" alt="터미널에서 스모크 테스트와 표지 한 장을 렌더하는 실제 출력" width="88%"></p>

```sh
git clone https://github.com/Cray5TP/blender-science-covers
cd blender-science-covers
blender -b --python covers/02_ceria_nanozyme/scene.py -- --out cover.png --samples 64 --res 1600 2120
```

Blender 5.2 이상이 PATH에 있거나 실행 파일 전체 경로가 필요해요. 렌더에는 그 밖의 설치가 없어요(NumPy는 Blender에 들어 있어요). `pip install pillow`는 테스트와 `post_fx.py`에서만 써요.

| 옵션 | 뜻 |
|---|---|
| `--out` | 출력 PNG (기본값: 장면 옆 `preview.png`) |
| `--samples` | Cycles 샘플 또는 Eevee TAA 샘플 |
| `--res W H` | 그림 크기(픽셀) |
| `--engine cycles\|eevee` | 기본은 `cycles`예요. `eevee`는 빠르지만 유리와 볼륨은 근사만 해요 |
| `--device cpu` | CPU 강제. 기본은 OptiX, CUDA, HIP, oneAPI, Metal 중 찾은 것을 써요 |

실행할 때마다 렌더 초, 오브젝트 수, 인스턴스 수가 든 `STATS {...}` 한 줄을 출력해요. `python covers/_common/post_fx.py in.png out.png`로 필름 느낌 색보정·번짐·그레인을 선택적으로 더할 수 있어요.

## 📊 결과

2026-12-14, Windows 11, Ryzen 9 7950X3D, RTX 4070 SUPER 12GB에서 Blender 5.2.4로 쟀어요. 표지마다 한 번씩, 긴 변 1600px, 64샘플, Cycles(OptiX)와 디노이즈로 렌더했어요. 모두 제가 잡은 3분 한도 안에 끝나서 Eevee로 바꾼 장면은 없어요. "렌더 시간"은 Blender가 렌더에 쓴 시간이에요. Blender를 열고 장면을 만드는 데 1.7~24초가 더 들어요(JSON의 `wall_seconds`, ZnO 장면은 총 24초, 소듐 양극은 30초예요).

- **중앙값 8.6초, 5.4초(세리아)~14.4초(유리기구).** 가장 느린 장면은 원자가 가장 많은 장면이 아니라 진짜 유리와 볼륨 액체가 있는 장면이에요.
- **원자 수는 싸요.** ZnO 장면은 인스턴스 구 146,264개를 10.6초에 그려요. 인스턴스가 0개인 유리기구 장면이 더 오래 걸려요.
- **코드가 짧아요.** 장면당 코드 63~139줄이에요(주석·빈 줄 제외).

**숫자 읽는 법:** 렌더 시간은 낮을수록 좋아요. 1600 px 그림 한 장에 5~14초는 빠른 편이에요. 가장 느린 건 원자가 가장 많은 장면이 아니라 진짜 유리와 액체가 있는 장면이에요. 유리는 컴퓨터가 빛을 계산하기 어려워서요. 코드 줄 수는 장면이 얼마나 적은 코드로 되는지 보여 줘요(적을수록 고치기 쉬워요). "20 / 20"은 장면마다 작은 그림이 빈 화면이 아니게 나오는지 보는 통과/실패 시험이에요. 장면이 돌아간다는 것만 증명하고 보기 좋은지는 증명하지 않아요(그건 만든 사람이 눈으로 봤어요). 시간은 그래픽 카드에 따라 달라요.

<table><tr>
<td width="50%"><img src="renders/02_ceria_nanozyme.png" alt="그림 1 세리아 나노자임"><br><sub><b>그림 1</b> <code>02_ceria_nanozyme</code>: 인스턴스 25,256개, 5.4초.</sub></td>
<td width="50%"><img src="renders/05_twisted_bilayer_graphene.png" alt="그림 2 비틀린 이중층 그래핀"><br><sub><b>그림 2</b> <code>05_twisted_bilayer_graphene</code>: 인스턴스 92,816개, 9.3초.</sub></td>
</tr><tr>
<td><img src="renders/06_magnetron_sputtering.png" alt="그림 3 마그네트론 스퍼터링"><br><sub><b>그림 3</b> <code>06_magnetron_sputtering</code>: 오브젝트 15개, 11.3초.</sub></td>
<td><img src="renders/09_gaa_nanosheet_transistor.png" alt="그림 4 GAA 트랜지스터"><br><sub><b>그림 4</b> <code>09_gaa_nanosheet_transistor</code>: 인스턴스 21,526개, 7.6초.</sub></td>
</tr></table>

다시 재려면 `python analysis/measure.py --blender <Blender 경로> --machine "내 CPU, 내 GPU"`를 실행하세요. [analysis/results.json](analysis/results.json)과 `renders/`의 PNG가 새로 만들어져요. 여기 미리보기는 64샘플 원본 렌더이고 후처리는 안 했어요. 내 PC에서 모든 장면이 렌더되는지는 `python tests/render_smoke.py --blender <경로> [<경로2> ...]`로 확인해요. 장면마다 256x320, Eevee, 4샘플로 그려서 PNG가 없거나 빈 그림이면 실패해요. 제 실행 결과는 [analysis/smoke.log](analysis/smoke.log)에 있어요. 터미널 GIF는 Blender 경로를 줄이고 로그 일부 줄을 건너뛰었고, 그 밖에는 고치지 않았어요.

## ⚙️ 동작 방식

- **공용 도우미 모듈 하나.** [covers/_common/bl_common.py](covers/_common/bl_common.py)에 장면 설정, Principled 재질 단축 함수, `spheres`(지오메트리 노드 인스턴스), `bonds`, `hulls`(팔면체·사면체), 복사본별 속성이 있는 `instances`, `streaks`(빛줄기), 조명, 카메라가 있어요.
- **폴더마다 장면 하나.** `covers/NN_name/scene.py`가 숫자로 모든 것을 만들어요. 07, 08번 장면은 자기 `data/` 폴더의 CIF를 `covers/_common/cif.py`의 작은 읽기 도구로 읽어요.
- **내려받는 자료 없음.** 모양·재질·빛이 모두 코드예요. 04번 장면의 하늘은 Blender 절차 하늘 텍스처예요. [THIRD_PARTY.md](THIRD_PARTY.md)를 보세요.

## 🛠️ 나만의 표지 만들기

저장소에 Claude Code 스킬 [skills/science-cover/SKILL.md](skills/science-cover/SKILL.md)가 들어 있어요. `skills/science-cover`를 `~/.claude/skills/`(또는 프로젝트의 `.claude/skills/`)에 복사하고 "X를 표지 스타일 콘셉트로 만들어 줘"라고 요청하세요. 주인공과 대비 하나 고르기, 실제 구조 숫자 쓰기, 장면 작성, 스모크 테스트, 등록까지 순서대로 안내해요. Claude 없이 체크리스트로 읽어도 돼요.

## ⚠️ 한계

- 한 대의 PC에서 표지당 한 번씩만 쟀어요. 실행마다 1~2초는 흔들리고, 다른 GPU에서는 많이 달라질 거예요. CPU만으로는 재지 않았어요.
- 시간은 Blender 5.2.4에서만 쟀어요. 5.3.0은 초소형 렌더 검사만 했고 성능은 재지 않았어요.
- 스모크 테스트는 "렌더되고 빈 그림이 아님"만 확인해요. "보기 좋은지"는 아니에요. 렌더는 제가 눈으로 확인했어요(10장 모음 시트와 여러 장의 전체 크기 보기). Eevee와 Cycles 결과를 나란히 비교하지는 않았고, Eevee는 유리와 볼륨을 근사만 해요.
- 구조는 읽기 쉽게 단순화했어요. WO3는 의사입방으로 그렸고, 무질서한 부분은 임의 그림이고, 소자 크기는 임의 단위예요. 장면을 과학 그림으로 그대로 쓰지 마세요.
- 07, 08, 09번 장면은 위쪽에 제목 자리 여백을 비워 뒀어요. 글자를 그리는 기능은 없어요.
- COD 사용 허가 문구는 포함한 파일 머리말에서 읽었어요. 빌드 환경에서 COD 웹사이트에는 접속하지 못해서 사이트를 다시 읽지는 못했어요.

## 📖 용어 풀이

- **블렌더:** 무료 3D 프로그램이에요. `blender -b`는 창 없이 돌려요.
- **절차적(procedural):** 손으로 모델링하지 않고 코드의 규칙과 숫자로 만든 거예요.
- **렌더 / 렌더 시간 / 샘플 / 노이즈 / 디노이즈:** 렌더는 장면을 그림으로 만드는 일이에요. 샘플은 픽셀당 시도 횟수라서 많을수록 깨끗하지만 오래 걸려요. 디노이즈는 남은 알갱이를 정리해요.
- **Cycles / Eevee:** 블렌더의 사실적인 렌더러(느리지만 유리가 정확)와 빠른 렌더러(유리·볼륨을 대충만 표현)예요.
- **GPU / OptiX / CUDA / HIP / oneAPI / Metal / CPU:** 그래픽 카드와, 블렌더가 NVIDIA·AMD·Intel·Apple 카드를 쓰는 방법들, 그리고 일반 처리 장치예요.
- **인스턴스:** 데이터를 함께 쓰는 한 물체의 여러 복사본이에요. 그래서 원자 10만 개도 가벼워요.
- **지오메트리 노드:** 규칙으로 모양을 만드는 블렌더의 노드 기반 도구예요.
- **껍질(hull) / 팔면체 / 사면체:** 원자 무리를 감싸는 입체 모양이에요. 팔면체는 면이 8개, 사면체는 4개예요.
- **결합 / 원자 / 빈자리(vacancy):** 결합은 두 원자를 잇는 것이고, 빈자리는 원자가 있어야 할 곳이 빈 거예요.
- **페로브스카이트, CsPbBr3, CeO2, ZnO, WO3, MOF-5, 그래핀:** 소재로 쓴 물질이에요. 빛을 내는 결정(페로브스카이트), 세륨 산화물 나노입자, 아연 산화물 반도체, 색이 변하는 텅스텐 산화물, 기체를 잡는 다공성 구조(MOF-5), 원자 한 겹 두께의 탄소판이에요.
- **모아레 무늬:** 고운 격자 두 장을 살짝 비틀어 겹치면 나타나는 더 큰 반복 무늬예요.
- **폴라론 / 자기 폴라론:** 전하 둘레에 생기는 작은 구름으로 근처 원자와 상호작용해요. 여기서는 작은 자석(스핀)을 한 방향으로 맞춰요.
- **플라즈마 / 마그네트론 스퍼터링:** 진공 방 안에서 표면에 얇은 막을 입히는 데 쓰는 빛나는 기체와 그 방법이에요.
- **GAA 나노시트 트랜지스터:** 얇은 판을 게이트가 빙 둘러싸는 요즘 칩의 스위치예요.
- **나노자임 / 나노결정 / 나노입자:** 쓸모 있는 성질을 가진 아주 작은 입자예요.
- **COD / CIF:** COD는 실제 결정 구조를 모은 무료 데이터베이스(Crystallography Open Database)이고, CIF는 그 파일 형식이에요.
- **DOI:** 과학 논문의 영구 웹 번호예요.
- **스킬(`SKILL.md`):** 일에 맞을 때 Claude Code가 불러 읽는 사용법 파일이에요.
- **스모크 테스트:** 일단 돌아가는지, 빈 결과가 나오지 않는지만 보는 빠른 점검이에요.
- **블룸 / 그레인 / 그레이드:** 사진 효과예요. 밝은 곳 주변의 빛 번짐, 필름 알갱이, 색 톤 보정이에요.
- **PATH / PNG / JSON / Pillow / NumPy:** 프로그램 찾는 폴더 목록, 그림 파일 형식, 데이터 글자 파일, 파이썬 라이브러리 둘(그림, 수학)이에요.
- **MIT:** 코드를 자유롭게 쓰고 고쳐도 된다는 라이선스예요.

## ⭐ 도움이 됐다면

다른 분들이 찾을 수 있게 저장소에 별을 눌러 주시고, PC와 GPU 정보와 함께 렌더 시간을 이슈로 알려 주세요.

## 📄 라이선스

MIT, (c) 2026 Cray5TP. 서드파티 내용은 [THIRD_PARTY.md](THIRD_PARTY.md)에 있어요.
