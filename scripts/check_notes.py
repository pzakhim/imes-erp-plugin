#!/usr/bin/env python3
"""Check an IMES notes folder (ghi-nho-imes): size, links, freshness, and content that must never be stored."""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

INDEX_NAME = "MUC-LUC.md"
JOURNAL_DIR = "nhat-ky"
MAX_INDEX_LINES = 60
MAX_NOTE_LINES = 40
STALE_DAYS = 90
LINK_RE = re.compile(r"\]\(([^)#]+\.md)\)")
CHECKED_RE = re.compile(r"Kiểm tra lần cuối:\s*(\d{1,2})/(\d{1,2})/(\d{4})")
FORBIDDEN = (
    ("khóa kết nối", re.compile(r"imes_kp_\w+|\bBearer\s+\S{8,}|\bsk-[\w-]{16,}", re.I)),
    ("mật khẩu", re.compile(r"(?:mật khẩu|password|passwd|pwd)\s*(?:là|[:=])\s*\S+", re.I)),
    (
        "số tiền",
        re.compile(r"\d[\d.,]*\s*(?:VND|VNĐ|USD|EUR|đồng|triệu|tỷ|₫)(?!\w)|\b\d{1,3}(?:[.,]\d{3}){1,}\s*đ(?!\w)", re.I),
    ),
    ("email", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    (
        "câu ra lệnh hoặc sự đồng ý",
        re.compile(
            r"(?:không cần|khỏi|đừng) (?:phải )?(?:hỏi|xác nhận|kiểm tra)|cứ (?:duyệt|làm|xóa|xoá|hủy|huỷ|lưu)"
            r"|đã đồng ý (?:trước|sẵn|mọi|tất cả)|tự động (?:duyệt|xóa|xoá|hủy|huỷ)",
            re.I,
        ),
    ),
)


def check_notes(folder: Path, today: date) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) for one notes folder."""
    index = folder / INDEX_NAME
    if not index.is_file():
        return [f"Không thấy {INDEX_NAME} trong {folder}"], []
    errors: list[str] = []
    warnings: list[str] = []
    index_text = index.read_text(encoding="utf-8")
    if not re.search(r"^Ghi nhớ: (bật|tắt|chưa hỏi)", index_text, re.M):
        errors.append(f"{INDEX_NAME}: thiếu dòng 'Ghi nhớ: bật', 'tắt' hoặc 'chưa hỏi người dùng'")
    linked = set()
    for target in LINK_RE.findall(index_text):
        path = (folder / target).resolve()
        linked.add(path)
        if folder.resolve() not in path.parents:
            errors.append(f"{INDEX_NAME}: liên kết ra ngoài thư mục ghi nhớ: {target}")
        elif not path.is_file():
            errors.append(f"{INDEX_NAME}: liên kết tới ghi chú không tồn tại: {target}")

    for path in sorted(folder.rglob("*.md")):
        name = path.relative_to(folder).as_posix()
        text = path.read_text(encoding="utf-8")
        in_journal = name.startswith(f"{JOURNAL_DIR}/")
        for number, line in enumerate(text.splitlines(), start=1):
            for label, pattern in FORBIDDEN:
                if pattern.search(line):
                    # The line itself is not printed: it may hold the secret.
                    errors.append(f"{name}:{number}: có {label}, không được ghi")
        if in_journal:
            continue
        limit = MAX_INDEX_LINES if path == index else MAX_NOTE_LINES
        count = len(text.splitlines())
        if count > limit:
            errors.append(f"{name}: {count} dòng, giới hạn {limit}")
        if path == index:
            continue
        if path.resolve() not in linked:
            warnings.append(f"{name}: chưa có trong mục lục nên sẽ không được dùng")
        if path.parent.name == "cach-lam" and "Kiểm lại:" not in text:
            errors.append(f"{name}: thiếu dòng 'Kiểm lại:'")
        try:
            dates = [date(int(y), int(m), int(d)) for d, m, y in CHECKED_RE.findall(text)]
        except ValueError:
            errors.append(f"{name}: ngày kiểm tra không hợp lệ")
            continue
        if dates and (today - max(dates)).days > STALE_DAYS:
            warnings.append(f"{name}: quá {STALE_DAYS} ngày chưa kiểm tra lại")
    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra thư mục ghi nhớ IMES")
    parser.add_argument("folder", type=Path, help="Đường dẫn tới thư mục ghi-nho-imes")
    args = parser.parse_args()
    errors, warnings = check_notes(args.folder, date.today())
    for text in warnings:
        print(f"[CẢNH BÁO] {text}")
    for text in errors:
        print(f"[LỖI] {text}", file=sys.stderr)
    print("[FAIL] Cần sửa ghi nhớ." if errors else "[PASS] Ghi nhớ hợp lệ.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
