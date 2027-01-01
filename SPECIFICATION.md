# OLVX 파일 형식 명세

버전 1.0 · [English](./SPECIFICATION.en.md)

| | |
| --- | --- |
| 확장자 | `.olvx` |
| MIME 타입 | `application/vnd.olivepen.olvx+zip` |
| 컨테이너 | ZIP |
| 본문 | XHTML (UTF-8) |

## 1. 파일 읽기

1. `.olvx` 파일을 ZIP 아카이브로 연다.
2. `mimetype` 항목의 값이 `application/vnd.olivepen.olvx+zip`인지 확인한다.
3. `META-INF/encryption.xml`이 있으면 [암호화된 문서](#6-암호화된-문서)로 처리한다. 6절에 따라 복호화한 뒤, 결과를 1단계부터 다시 처리한다.
4. `META-INF/manifest.xml`에서 형식 버전을 확인한다. 주 버전이 `1`보다 크면 지원하지 않는 형식으로 간주하고 읽기를 중단한다.
5. `meta.xml`에서 제목을, `content.xhtml`에서 본문을 읽는다.

암호화되지 않은 문서에서 본문만 추출할 때는 `content.xhtml`을 직접 읽을 수 있다.

## 2. 패키지 구성

| 경로 | 필수 | 내용 |
| --- | --- | --- |
| `mimetype` | 예 | MIME 타입. ZIP의 첫 번째 항목이며 비압축 상태로 저장 |
| `META-INF/manifest.xml` | 예 | 형식 버전, 생성 프로그램, 항목 목록 |
| `meta.xml` | 예 | 제목, 생성·수정 일시, 용지 설정 |
| `content.xhtml` | 예 | 본문 |
| `styles.xml` | | 문서에서 사용하는 스타일 |
| `attachments/` | | 이미지와 첨부 파일 |
| `history/updates.bin` | | 변경 이력 |
| `source/` | | 가져온 문서의 원본 파일 |
| `preview.png` | | 미리보기 이미지 |

이 명세에 정의되지 않은 항목은 파일을 읽을 때 무시해야 하며, 다시 저장할 때는 보존해야 한다.

`mimetype`은 ZIP의 첫 번째 항목이어야 하며, 압축하지 않고 추가 필드(extra field) 없이 저장해야 한다. 파일은 `50 4B 03 04`로 시작하며, MIME 타입은 오프셋 38에 기록된다. 따라서 압축을 해제하지 않고도 파일 형식을 판별할 수 있다.

## 3. `META-INF/manifest.xml`

```xml
<manifest xmlns="urn:olivepen:olvx:manifest" format="olvx" version="1.0" generator="OlivePen 1.0.0">
  <item path="meta.xml" media-type="application/xml"/>
  <item path="content.xhtml" media-type="application/xhtml+xml"/>
</manifest>
```

`version`은 `주 버전.부 버전` 형식이다. 읽기 구현은 주 버전이 `1`인 문서를 부 버전에 관계없이 읽을 수 있어야 한다. 더 높은 부 버전에서 추가된 항목과 속성은 2절과 5절의 보존 규칙에 따라 처리해야 한다.

## 4. `meta.xml`

```xml
<meta xmlns="urn:olivepen:olvx:meta"
      xmlns:dc="http://purl.org/dc/elements/1.1/"
      xmlns:dcterms="http://purl.org/dc/terms/">
  <dc:identifier>d260a8dm1h7hd50mn</dc:identifier>
  <dc:title>주간 회의록</dc:title>
  <dc:language>ko-KR</dc:language>
  <dcterms:created>2027-01-01T00:00:00.000Z</dcterms:created>
  <dcterms:modified>2027-01-01T00:00:00.000Z</dcterms:modified>
  <page size="A4" width="210" height="297" orientation="portrait">
    <margins unit="mm" top="20" right="25" bottom="20" left="25"/>
  </page>
</meta>
```

- 문서 메타데이터에는 [Dublin Core](https://www.dublincore.org/specifications/dublin-core/dcmi-terms/) 요소를 사용한다.
- 날짜와 시간은 UTC로 기록해야 하며, 밀리초까지 포함해야 한다.
- `width`와 `height`는 세로 방향 기준 용지 크기이며, 단위는 mm이다. `size`는 용지 규격 이름이다. `size`가 나타내는 용지 크기와 `width`, `height`의 값이 일치하지 않으면 `width`와 `height`를 우선해야 한다.
- `<header-footer>`(머리글·바닥글)와 `<properties>`(문서 속성)는 포함할 수 있다.

## 5. `content.xhtml`

루트 요소는 XHTML 네임스페이스(`http://www.w3.org/1999/xhtml`)의 `<html>`이며, 본문은 `<body>`에 저장한다. DOCTYPE은 사용해서는 안 된다.

문서 제목은 `meta.xml`의 `dc:title`을 기준으로 한다. `content.xhtml`의 `<title>`에는 `dc:title`과 동일한 값을 저장해야 한다.

지원하지 않는 블록 요소와 블록의 속성은 문서를 다시 저장할 때 보존해야 한다.

### 5.1 블록

| 블록 | 표기 |
| --- | --- |
| 문단 | `<p>` |
| 소제목 | `<p data-olv-role="subhead">` |
| 제목 수준 1–4 | `<h1>` – `<h4>` |
| 목록 | `<ul>`, `<ol>`, `<li>` |
| 체크리스트 | `<ul data-olv-list="check">`, `<li data-olv-checked="true">` |
| 인용문 | `<blockquote>` |
| 표 | `<table>`, `<tr>`, `<th>`, `<td>`. 셀 병합은 `colspan`, `rowspan` |
| 이미지 | `<figure>`, `<img>`, `<figcaption>` |
| 코드 블록 | `<pre><code class="language-python">` |
| 구분선 | `<hr/>` |
| 페이지 나누기 | `<hr class="olv-page-break"/>` |
| 자동 목차 | `<nav class="olv-toc"/>`. 요소의 내용은 비어 있으며, 목차는 문서의 제목 요소를 기준으로 생성 |
| 알림 상자 | `<aside class="olv-callout" data-olv-kind="info">`. 종류는 `info`, `tip`, `caution`, `important` |
| 스티커 메모 | `<aside class="olv-sticky" data-olv-color="yellow">` |
| 열 레이아웃 | `<div class="olv-columns">` 안에 `<div class="olv-column">` |
| 다단 | `<section class="olv-multicol" data-olv-count="2">` |

목록 항목, 표 셀, 인용문, 알림 상자, 스티커 메모, 열에는 다른 블록을 중첩할 수 있다. 표 셀에 문단을 중첩한 예는 `<td><p>내용</p></td>`이다.

블록의 `id`는 문서 내에서 고유해야 한다.

### 5.2 글자와 링크

| 내용 | 표기 |
| --- | --- |
| 굵게, 기울임, 밑줄, 취소선 | `<strong>`, `<em>`, `<u>`, `<s>` |
| 글자 색, 크기, 글꼴, 자간 | `<span data-olv-color="#rrggbb" data-olv-size="12" data-olv-font="글꼴" data-olv-letter="-5">` |
| 형광펜 | `<mark data-olv-color="#rrggbb">` |
| 웹 링크 | `<a href="https://…">`. `http`, `https`, `mailto`만 허용 |
| 문서 링크 | `<a class="olv-doc-link" data-olv-doc="문서 ID">` |
| 줄 바꿈 | `<br/>` |
| 각주, 미주 | `<span class="olv-note" data-olv-kind="foot">`, `data-olv-kind="end"` |
| 글 안의 이미지 | `<img data-olv-place="char">` |

- 글자 크기는 pt 단위이며, 자간은 글자 크기에 대한 백분율로 지정한다.
- 각주와 미주의 내용은 `<span>`에 저장해야 하며, 번호는 포함해서는 안 된다. 각주와 미주의 번호는 각각 문서에 나타나는 순서대로 부여해야 한다. 본문을 추출할 때는 각주와 미주를 본문과 구분해 처리해야 한다.

### 5.3 이미지

`src`의 값은 다음 두 형식 중 하나여야 한다. 외부 이미지 URL을 사용해서는 안 된다.

- `attachments/…`: 패키지에 포함된 이미지 파일
- `sticker:…`: OlivePen 내장 스티커. 이미지 데이터는 패키지에 포함되지 않는다. 스티커를 표시할 수 없는 구현은 `alt` 텍스트를 사용해야 한다.

이미지의 크기와 모양은 다음 속성으로 지정한다. 원본 이미지 데이터는 변경해서는 안 된다.

| 속성 | 값 |
| --- | --- |
| `data-olv-width`, `data-olv-height` | 표시 크기(pt). 모든 변형을 적용한 후의 크기 |
| `data-olv-crop` | 왼쪽, 위, 오른쪽, 아래 순서의 자르기 비율(%). 각 값은 공백으로 구분하며, 왼쪽과 오른쪽의 합, 위와 아래의 합은 각각 95 이하 |
| `data-olv-flip` | `h`(좌우), `v`(상하), `hv` |
| `data-olv-rotate` | 시계 방향 회전 각도. `90`, `180`, `270` |
| `data-olv-bright`, `data-olv-contrast` | 밝기, 대비. -100 이상 100 이하의 정수 |
| `data-olv-border` | 테두리 굵기(pt). 0 초과 20 이하 |
| `data-olv-radius` | 모서리 반지름(pt). 0 초과 500 이하 |

변형은 자르기, 뒤집기, 회전 순으로 적용해야 한다. 속성이 없거나 속성값이 허용 범위를 벗어나면 해당 변형을 적용해서는 안 된다.

### 5.4 표의 계산식

셀의 계산식은 `data-olv-formula` 속성에 기록해야 한다. 마지막 계산 결과는 셀의 텍스트로 저장해야 한다. 문서를 표시할 때는 계산식을 다시 평가하지 않고 셀의 텍스트를 사용할 수 있다.

```xml
<td data-olv-formula="sum(above)"><p>1,250</p></td>
```

계산식은 다음 요소로 구성된다.

| 요소 | 표기 |
| --- | --- |
| 연산 | `+`, `-`, `*`, `/`, 괄호 |
| 숫자 | `10`, `0.5`, `10%` |
| 셀 | `B5`. 열은 `A`–`ZZ`, 행은 `1`–`999` |
| 범위 | `A1:B3`, `above`(같은 열의 위쪽 셀), `left`(같은 행의 왼쪽 셀) |
| 집계 함수 | `sum`, `avg`, `count`, `max`, `min`, `product` |
| 소수 처리 | `round`, `rounddown`, `roundup`. 예: `round(B5/3,2)` |

계산식을 해석할 수 없으면 셀의 텍스트와 속성을 그대로 유지해야 한다.

## 6. 암호화된 문서

암호화된 OLVX 패키지는 다음 세 항목으로 구성된다.

| 경로 | 내용 |
| --- | --- |
| `mimetype` | 일반 문서와 동일 |
| `META-INF/encryption.xml` | 키 생성 매개변수와 암호화 방식 |
| `sealed.bin` | 암호화한 OLVX 패키지 전체 |

```xml
<encryption xmlns="urn:olivepen:olvx:encryption" version="1">
  <kdf algorithm="argon2id" memory="65536" iterations="3" parallelism="1" salt="…"/>
  <cipher algorithm="xchacha20poly1305" nonce="…"/>
  <document id="…"/>
</encryption>
```

1. 암호를 Unicode NFC로 정규화한 뒤 UTF-8로 인코딩한다.
2. Argon2id(버전 0x13)를 사용해 32바이트 키를 생성한다. `memory`의 단위는 KiB이다. `salt`는 16바이트 값을 16진수 문자열로 표현한 것이다.
3. XChaCha20-Poly1305로 `sealed.bin`을 복호화한다. `nonce`는 24바이트 값을 16진수 문자열로 표현한 것이다. AAD는 문자열 `olivepen-olvx-sealed-1`을 ASCII로 인코딩한 22바이트의 데이터이다.

복호화 결과는 일반 OLVX 패키지이다. 제목과 이미지를 포함한 문서 내용 전체가 암호화된다. 문서 내용을 복호화하려면 암호가 필요하다. 암호를 분실하면 문서를 복구할 수 없다.

## 7. 보안 및 유효성 검사

신뢰할 수 없는 OLVX 파일을 처리하는 구현은 다음 요구사항을 준수해야 한다.

- 압축 해제 후의 데이터 크기를 제한해야 한다.
- 상위 경로 참조(`..`) 또는 절대 경로가 포함된 항목은 거부해야 한다.
- DOCTYPE이 포함된 XML은 거부해야 한다.
- 본문을 웹 페이지에 표시할 때는 허용된 요소와 속성만 남겨야 한다.
- 키를 생성하기 전에 Argon2id 매개변수가 허용 범위에 있는지 확인해야 한다.

OlivePen의 제한값은 다음과 같다. 다른 구현은 실행 환경에 따라 더 낮은 제한값을 사용할 수 있다.

| 항목 | 제한 |
| --- | --- |
| 본문 | 64MiB |
| 개별 항목 | 512MiB |
| 전체 크기 | 2GiB |
| 항목 수 | 10,000개 |
| Argon2id 메모리 | 8–256MiB |
| Argon2id 반복 횟수 | 1–10회 |
| Argon2id 병렬도 | 1–4 |
