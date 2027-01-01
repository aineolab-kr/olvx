# OLVX

[English](./README.en.md)

`.olvx`는 [OlivePen](https://aineolab.kr/store/olivepen)의 문서 형식입니다. ZIP 파일 안에 XHTML 본문과 이미지가 들어 있어 OlivePen 없이도 내용을 읽을 수 있습니다.

이 저장소에는 형식 명세와 예제 코드, 샘플 파일이 있습니다. 파일 내용은 [웹 뷰어](https://aineolab.kr/olvx)에서도 확인할 수 있습니다.

## 사용 방법

본문은 Python 표준 라이브러리만으로 꺼낼 수 있습니다.

```python
import zipfile

with zipfile.ZipFile("samples/sample.olvx") as z:
    print(z.read("content.xhtml").decode("utf-8"))
```

Python 예제 코드는 문서를 마크다운으로 변환합니다. 별도의 패키지 설치는 필요하지 않습니다.

```bash
python3 examples/read_olvx.py samples/sample.olvx
```

이미지는 `attachments/` 경로로 표시됩니다. 이미지 파일은 ZIP에서 따로 추출합니다.

```bash
unzip samples/sample.olvx 'attachments/*'
```

JavaScript 예제는 본문 XHTML을 그대로 출력합니다. 압축 해제에 [fflate](https://github.com/101arrowz/fflate)를 사용합니다.

```bash
npm install fflate
node examples/read_olvx.mjs samples/sample.olvx
```

## 파일 구조

```text
document.olvx
├── mimetype                 application/vnd.olivepen.olvx+zip
├── META-INF/manifest.xml    형식 버전, 항목 목록
├── meta.xml                 제목, 날짜, 용지 설정
├── content.xhtml            본문
└── attachments/             이미지와 첨부 파일
```

본문에는 `<h1>`, `<p>`, `<table>` 같은 HTML 태그를 사용합니다. OlivePen 전용 기능은 `data-olv-*` 속성과 `olv-*` 클래스로 표현합니다. 지원하지 않는 속성을 무시해도 본문은 읽을 수 있습니다.

태그와 속성은 [형식 명세](./SPECIFICATION.md)에 정의되어 있습니다.

## 샘플

| 파일 | 내용 |
| --- | --- |
| [`sample.olvx`](./samples/sample.olvx) | 이미지, 표, 체크리스트, 각주가 있는 문서 |
| [`sample.md`](./samples/sample.md) | `sample.olvx`를 Python 예제로 변환한 결과. 이미지는 `samples/attachments/`에 있습니다 |
| [`sample-locked.olvx`](./samples/sample-locked.olvx) | 암호로 잠근 문서. 복호화 구현을 시험할 때 씁니다. 암호는 `olive1234` |

## 제한 사항

- 예제 코드는 `.olvx` 파일 읽기만 지원합니다. 암호로 잠긴 문서는 열 수 없습니다.
- 마크다운으로 변환하면 글자 색, 셀 병합, 스티커 메모의 모양은 유지되지 않습니다.

명세와 실제 파일이 일치하지 않거나 예제 코드로 파일을 읽을 수 없는 경우 GitHub 이슈로 보고할 수 있습니다. 이슈에는 개인 문서 대신 문제를 재현할 수 있는 예제 파일을 첨부합니다.

## 라이선스

명세, 예제 코드, 샘플 파일에는 [MIT 라이선스](./LICENSE)가 적용됩니다. OlivePen 프로그램은 적용 대상이 아닙니다.
