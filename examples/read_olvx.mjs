// OLVX 문서의 제목과 본문(XHTML)을 꺼낸다.
//
//   npm install fflate
//   node read_olvx.mjs sample.olvx > content.xhtml
//
// readOlvx()는 브라우저에서도 그대로 쓸 수 있다.
import { strFromU8, unzipSync } from "fflate";

const MIMETYPE = "application/vnd.olivepen.olvx+zip";
const MAX_XML = 64 * 1024 * 1024; // 압축을 푼 항목 하나의 한도
const WANTED = new Set(["mimetype", "META-INF/encryption.xml", "meta.xml", "content.xhtml"]);

/** @param {Uint8Array} bytes .olvx 파일의 내용 */
export function readOlvx(bytes) {
  const files = unzipSync(bytes, {
    filter: (file) => WANTED.has(file.name) && file.originalSize <= MAX_XML,
  });
  const text = (name) => (files[name] ? strFromU8(files[name]) : null);

  if (text("mimetype")?.trim() !== MIMETYPE) throw new Error("OLVX 파일이 아닙니다.");
  if (files["META-INF/encryption.xml"]) throw new Error("암호로 잠긴 문서입니다.");

  const meta = text("meta.xml");
  const xhtml = text("content.xhtml");
  if (meta === null || xhtml === null) throw new Error("문서 정보나 본문이 없습니다.");
  return { meta, xhtml };
}

// 명령으로 실행했을 때
if (typeof process !== "undefined" && process.argv[1]?.endsWith("read_olvx.mjs")) {
  const { readFile } = await import("node:fs/promises");
  const path = process.argv[2];
  if (!path) {
    console.error("사용법: node read_olvx.mjs 문서.olvx");
    process.exit(1);
  }
  try {
    process.stdout.write(readOlvx(new Uint8Array(await readFile(path))).xhtml);
  } catch (error) {
    console.error(`읽지 못했습니다: ${error.message}`);
    process.exit(1);
  }
}
