
# import re

# def clean_text(text):
#     text = re.sub(r"SP\s*21\s*:\s*2005", "", text)
#     text = re.sub(r"\n\d+\.\d+\n", "\n", text)
#     text = re.split(r"For detailed information", text)[0]

#     text = re.sub(r"[ \t]+", " ", text)
#     text = re.sub(r"\n\s*\n+", "\n\n", text)
#     text = re.sub(r"\n+", "\n", text)

#     text = re.sub(r"(\d+\.\d+)([A-Za-z])", r"\1 \2", text)
#     text = re.sub(r"(\d+\.)([A-Za-z])", r"\1 \2", text)

#     return text.strip()


# def split_into_standards(text):
#     pattern = r"SUMMARY\s+OF\s*\n\s*IS\s*\d+[^\n]*"
#     matches = list(re.finditer(pattern, text))

#     print("Total matches found:", len(matches))

#     standards = []

#     for i in range(len(matches)):
#         start = matches[i].start()
#         window_size = 3000
#         end = min(start + window_size, len(text))

#         raw_chunk = text[start:end]
#         chunk = clean_text(raw_chunk)

#         # Trim next standard if exists
#         matches_in_chunk = list(re.finditer(r"SUMMARY\s+OF\s*\n\s*IS\s*\d+", chunk))
#         if len(matches_in_chunk) > 1:
#             second_start = matches_in_chunk[1].start()
#             chunk = chunk[:second_start]

#         # 🔹 Extract header start
#         header_match = re.search(r"IS\s*\d+[^\n]*", chunk)
#         if not header_match:
#             continue

#         start_pos = header_match.start()

#         # 🔥 NEW HEADER EXTRACTION (FIXED)
#         lines = chunk[start_pos:].split("\n")

#         clean_lines = []
#         revision = ""
#         capture_started = False

#         for line in lines:
#             line = line.strip()

#             if not line:
#                 continue

#             # Start AFTER IS line
#             if not capture_started:
#                 if re.match(r"^IS\s*\d+", line):
#                     capture_started = True
#                     first_line = line
#                 continue

#             line_lower = line.lower()

#             # Capture revision
#             if "revision" in line_lower:
#                 revision = line
#                 continue

#             # 🔴 STOP when section starts
#             if re.match(r"^\d+", line):
#                 break

#             if re.match(r"^(a\)|b\)|c\))", line_lower):
#                 break

#             if line_lower.startswith(("scope", "requirements", "application")):
#                 break

#             if line_lower.startswith(("table", "note")):
#                 break

#             # 🔥 FILTER: ignore noisy right-column text
#             # (sentence-like lowercase lines)
#             if line.islower() or len(line.split()) > 12:
#                 continue

#             # Accept only valid title lines
#             clean_lines.append(line)

#             # Safety: max 1–2 lines
#             if len(clean_lines) >= 1:
#                 break

#         # 🔹 Extract ID
#         id_match = re.search(
#             r"IS\s*\d+(?:\s*\(PART\s*\d+\))?\s*:\s*\d{4}",
#             first_line,
#             re.IGNORECASE
#         )
#         if not id_match:
#             continue

#         standard_id = id_match.group().upper()
#         standard_id = re.sub(r"\s+", " ", standard_id)
#         standard_id = standard_id.replace(" :", ":")
#         standard_id = re.sub(r"\(PART\s*(\d+)\)", r"(PART \1)", standard_id)

#         # 🔹 Extract title
#         title_parts = [first_line.replace(id_match.group(), "").strip()]
#         title_parts.extend(clean_lines)

#         title = " ".join(title_parts)
#         title = re.sub(r"\s+", " ", title).strip()

#         if revision:
#             title = f"{title} {revision}"

#         standards.append({
#             "standard_id": standard_id,
#             "title": title,
#             "content": chunk
#         })

#     return standards
import re

def clean_text(text):
    text = re.sub(r"SP\s*21\s*:\s*2005", "", text)
    text = re.sub(r"\n\d+\.\d+\n", "\n", text)
    text = re.split(r"For detailed information", text)[0]

    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    text = re.sub(r"\n+", "\n", text)

    text = re.sub(r"(\d+\.\d+)([A-Za-z])", r"\1 \2", text)
    text = re.sub(r"(\d+\.)([A-Za-z])", r"\1 \2", text)

    return text.strip()


# 🔹 Scope extraction function
def extract_scope(content):
    if not content:
        return ""

    content = re.sub(r"\s+", " ", content)

    match = re.search(r"scope\s*[—\-:]?\s*(.*)", content, re.IGNORECASE)
    if not match:
        return ""

    scope_text = match.group(1).strip()

    # 🔹 Primary method
    candidate = scope_text[:200]
    candidate = re.sub(r"^\d+(\.\d+)*\s*", "", candidate)

    sentence_match = re.search(r"(.+?\.)", candidate)
    if sentence_match:
        result = sentence_match.group(1).strip()
    else:
        result = candidate

    # 🔥 Fallback condition (important)
    if len(result) < 40 or re.search(r"(mm|kg|percent|MPa)", result):
        # try finding 1.1 style line
        match_11 = re.search(r"\b1\.\d+\s+(.*?)(\.)", scope_text)
        if match_11:
            return match_11.group(1).strip() + "."

    return result
def split_into_standards(text):
    pattern = r"SUMMARY\s+OF\s*\n\s*IS\s*\d+[^\n]*"
    matches = list(re.finditer(pattern, text))

    print("Total matches found:", len(matches))

    standards = []

    for i in range(len(matches)):
        start = matches[i].start()
        window_size = 3000
        end = min(start + window_size, len(text))

        raw_chunk = text[start:end]
        chunk = clean_text(raw_chunk)

        # Trim next standard if exists
        matches_in_chunk = list(re.finditer(r"SUMMARY\s+OF\s*\n\s*IS\s*\d+", chunk))
        if len(matches_in_chunk) > 1:
            second_start = matches_in_chunk[1].start()
            chunk = chunk[:second_start]

        # 🔹 Extract header start
        header_match = re.search(r"IS\s*\d+[^\n]*", chunk)
        if not header_match:
            continue

        start_pos = header_match.start()

        # 🔥 NEW HEADER EXTRACTION (FIXED)
        lines = chunk[start_pos:].split("\n")

        clean_lines = []
        revision = ""
        capture_started = False

        for line in lines:
            line = line.strip()

            if not line:
                continue

            # Start AFTER IS line
            if not capture_started:
                if re.match(r"^IS\s*\d+", line):
                    capture_started = True
                    first_line = line
                continue

            line_lower = line.lower()

            # Capture revision
            if "revision" in line_lower:
                revision = line
                continue

            # 🔴 STOP when section starts
            if re.match(r"^\d+", line):
                break

            if re.match(r"^(a\)|b\)|c\))", line_lower):
                break

            if line_lower.startswith(("scope", "requirements", "application")):
                break

            if line_lower.startswith(("table", "note")):
                break

            # 🔥 FILTER: ignore noisy right-column text
            if line.islower() or len(line.split()) > 12:
                continue

            clean_lines.append(line)

            if len(clean_lines) >= 1:
                break

        # 🔹 Extract ID
        id_match = re.search(
            r"IS\s*\d+(?:\s*\(PART\s*\d+\))?\s*:\s*\d{4}",
            first_line,
            re.IGNORECASE
        )
        if not id_match:
            continue

        standard_id = id_match.group().upper()
        standard_id = re.sub(r"\s+", " ", standard_id)
        standard_id = standard_id.replace(" :", ":")
        standard_id = re.sub(r"\(PART\s*(\d+)\)", r"(PART \1)", standard_id)

        # 🔹 Extract title
        title_parts = [first_line.replace(id_match.group(), "").strip()]
        title_parts.extend(clean_lines)

        title = " ".join(title_parts)
        title = re.sub(r"\s+", " ", title).strip()

        if revision:
            title = f"{title} {revision}"

        # 🔹 NEW: Extract scope from chunk
        scope = extract_scope(chunk)

        standards.append({
            "standard_id": standard_id,
            "title": title,
            "content": chunk,
            "scope": scope   # ✅ added
        })

    return standards