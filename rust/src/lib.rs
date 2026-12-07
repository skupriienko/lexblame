#![forbid(unsafe_code)]

use std::collections::{BTreeMap, BTreeSet};

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
                c => out.push(c),
            }
        }
        out.push('"');
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn new(s: &'a str) -> Self {
            Self {
                bytes: s.as_bytes(),
                pos: 0,
            }
        }

        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn next(&mut self) -> Option<u8> {
            let b = self.peek()?;
            self.pos += 1;
            Some(b)
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'{') => self.parse_object(),
                Some(b'[') => self.parse_array(),
                Some(b't') => self.parse_literal(b"true", JsonValue::Bool(true)),
                Some(b'f') => self.parse_literal(b"false", JsonValue::Bool(false)),
                Some(b'n') => self.parse_literal(b"null", JsonValue::Null),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                Some(c) => Err(format!("Unexpected character '{}' at {}", c as char, self.pos)),
                None => Err("Unexpected end of JSON".to_string()),
            }
        }

        fn parse_literal(&mut self, lit: &[u8], val: JsonValue) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(lit) {
                self.pos += lit.len();
                Ok(val)
            } else {
                Err(format!("Invalid literal at {}", self.pos))
            }
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.next() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            let mut out = String::new();
            while let Some(b) = self.next() {
                match b {
                    b'"' => return Ok(out),
                    b'\\' => match self.next() {
                        Some(b'"') => out.push('"'),
                        Some(b'\\') => out.push('\\'),
                        Some(b'/') => out.push('/'),
                        Some(b'b') => out.push('\u{0008}'),
                        Some(b'f') => out.push('\u{000c}'),
                        Some(b'n') => out.push('\n'),
                        Some(b'r') => out.push('\r'),
                        Some(b't') => out.push('\t'),
                        Some(b'u') => {
                            let hex = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&hex) {
                                if self.next() != Some(b'\\') || self.next() != Some(b'u') {
                                    return Err("Invalid UTF-16 surrogate pair".to_string());
                                }
                                let low = self.read_hex4()?;
                                let code = 0x10000
                                    + (((hex as u32 - 0xD800) << 10) | (low as u32 - 0xDC00));
                                let ch = char::from_u32(code).ok_or("Invalid codepoint")?;
                                out.push(ch);
                            } else {
                                let ch = char::from_u32(hex as u32).ok_or("Invalid codepoint")?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Invalid escape sequence".to_string()),
                    },
                    c if c < 0x80 => out.push(c as char),
                    _ => {
                        self.pos -= 1;
                        let rest = std::str::from_utf8(&self.bytes[self.pos..])
                            .map_err(|_| "Invalid UTF-8".to_string())?;
                        let ch = rest.chars().next().ok_or("EOF in string")?;
                        self.pos += ch.len_utf8();
                        out.push(ch);
                    }
                }
            }
            Err("Unterminated string".to_string())
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            let mut val: u16 = 0;
            for _ in 0..4 {
                let b = self.next().ok_or("Unexpected EOF in \\uXXXX")?;
                let d = match b {
                    b'0'..=b'9' => (b - b'0') as u16,
                    b'a'..=b'f' => (b - b'a' + 10) as u16,
                    b'A'..=b'F' => (b - b'A' + 10) as u16,
                    _ => return Err("Invalid hex digit".to_string()),
                };
                val = (val << 4) | d;
            }
            Ok(val)
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while matches!(self.peek(), Some(b'0'..=b'9')) {
                self.pos += 1;
            }
            if self.peek() == Some(b'.') {
                is_float = true;
                self.pos += 1;
                while matches!(self.peek(), Some(b'0'..=b'9')) {
                    self.pos += 1;
                }
            }
            if matches!(self.peek(), Some(b'e') | Some(b'E')) {
                is_float = true;
                self.pos += 1;
                if matches!(self.peek(), Some(b'+') | Some(b'-')) {
                    self.pos += 1;
                }
                while matches!(self.peek(), Some(b'0'..=b'9')) {
                    self.pos += 1;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos])
                .map_err(|_| "Invalid number".to_string())?;
            if is_float {
                let f: f64 = s.parse().map_err(|_| format!("Invalid float: {s}"))?;
                Ok(JsonValue::Float(f))
            } else {
                let i: i64 = s.parse().map_err(|_| format!("Invalid int: {s}"))?;
                Ok(JsonValue::Int(i))
            }
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.next();
            let mut arr = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.next();
                return Ok(JsonValue::Array(arr));
            }
            loop {
                arr.push(self.parse_value()?);
                self.skip_ws();
                match self.next() {
                    Some(b',') => continue,
                    Some(b']') => return Ok(JsonValue::Array(arr)),
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.next();
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.next();
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.next() != Some(b':') {
                    return Err("Expected ':' in object".to_string());
                }
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.next() {
                    Some(b',') => continue,
                    Some(b'}') => return Ok(JsonValue::Object(map)),
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }

    pub fn parse_json(s: &str) -> Result<JsonValue, String> {
        let mut p = Parser::new(s);
        let val = p.parse_value()?;
        p.skip_ws();
        if p.pos != p.bytes.len() {
            return Err("Trailing data after JSON value".to_string());
        }
        Ok(val)
    }
}

fn extract_modals(text: &str) -> Vec<String> {
    let words: Vec<String> = text
        .split(|c: char| !c.is_ascii_alphanumeric())
        .filter(|w| !w.is_empty())
        .map(|w| w.to_ascii_uppercase())
        .collect();
    let mut found = Vec::new();
    let mut i = 0;
    while i < words.len() {
        if i + 1 < words.len() && words[i + 1] == "NOT" && matches!(words[i].as_str(), "MUST" | "SHALL" | "MAY") {
            found.push(format!("{} NOT", words[i]));
            i += 2;
            continue;
        }
        if matches!(words[i].as_str(), "MUST" | "SHALL" | "SHOULD" | "MAY" | "REQUIRED" | "OPTIONAL") {
            found.push(words[i].clone());
        }
        i += 1;
    }
    found
}

fn extract_numbers(text: &str) -> Vec<String> {
    let chars: Vec<char> = text.chars().collect();
    let mut nums = Vec::new();
    let mut i = 0;
    while i < chars.len() {
        if chars[i].is_ascii_digit() {
            let start = i;
            let mut has_dot = false;
            while i < chars.len() {
                if chars[i].is_ascii_digit() {
                    i += 1;
                } else if chars[i] == '.' && !has_dot && i + 1 < chars.len() && chars[i + 1].is_ascii_digit() {
                    has_dot = true;
                    i += 1;
                } else {
                    break;
                }
            }
            nums.push(chars[start..i].iter().collect());
            continue;
        }
        i += 1;
    }
    nums
}

fn modal_rank(m: &str) -> i32 {
    match m {
        "MAY" | "OPTIONAL" => 1,
        "SHOULD" => 2,
        "SHALL" | "MUST" | "REQUIRED" => 3,
        "MAY NOT" | "SHALL NOT" | "MUST NOT" => 4,
        _ => 0,
    }
}

pub fn diff_lex_amendments(base_clauses: &[JsonValue], head_clauses: &[JsonValue]) -> JsonValue {
    let mut base_map: BTreeMap<String, (String, String)> = BTreeMap::new();
    for c in base_clauses {
        let Some(m) = c.as_object() else { continue };
        let id = m.get("id").and_then(|v| v.as_str()).unwrap_or("").trim();
        if id.is_empty() {
            continue;
        }
        let text = m.get("text").and_then(|v| v.as_str()).unwrap_or("").to_string();
        let author = m.get("author").and_then(|v| v.as_str()).unwrap_or("unknown").to_string();
        base_map.insert(id.to_string(), (text, author));
    }

    let mut head_map: BTreeMap<String, (String, String)> = BTreeMap::new();
    for c in head_clauses {
        let Some(m) = c.as_object() else { continue };
        let id = m.get("id").and_then(|v| v.as_str()).unwrap_or("").trim();
        if id.is_empty() {
            continue;
        }
        let text = m.get("text").and_then(|v| v.as_str()).unwrap_or("").to_string();
        let author = m.get("author").and_then(|v| v.as_str()).unwrap_or("unknown").to_string();
        head_map.insert(id.to_string(), (text, author));
    }

    let mut all_ids: BTreeSet<String> = BTreeSet::new();
    for k in base_map.keys() {
        all_ids.insert(k.clone());
    }
    for k in head_map.keys() {
        all_ids.insert(k.clone());
    }

    let mut added = 0i64;
    let mut removed = 0i64;
    let mut modified = 0i64;
    let mut unchanged = 0i64;
    let mut modal_shift_count = 0i64;
    let mut threshold_mutation_count = 0i64;
    let mut amendments: Vec<JsonValue> = Vec::new();

    for id in &all_ids {
        match (base_map.get(id), head_map.get(id)) {
            (None, Some((h_text, h_auth))) => {
                added += 1;
                let mut a = BTreeMap::new();
                a.insert("clause_id".to_string(), JsonValue::Str(id.clone()));
                a.insert("change_type".to_string(), JsonValue::Str("added".to_string()));
                a.insert("blame_author".to_string(), JsonValue::Str(h_auth.clone()));
                a.insert("modal_shift".to_string(), JsonValue::Null);
                a.insert("severity".to_string(), JsonValue::Str("info".to_string()));
                a.insert("threshold_mutations".to_string(), JsonValue::Array(Vec::new()));
                a.insert("head_text".to_string(), JsonValue::Str(h_text.clone()));
                amendments.push(JsonValue::Object(a));
            }
            (Some((b_text, b_auth)), None) => {
                removed += 1;
                let mut a = BTreeMap::new();
                a.insert("clause_id".to_string(), JsonValue::Str(id.clone()));
                a.insert("change_type".to_string(), JsonValue::Str("removed".to_string()));
                a.insert("blame_author".to_string(), JsonValue::Str(b_auth.clone()));
                a.insert("modal_shift".to_string(), JsonValue::Null);
                a.insert("severity".to_string(), JsonValue::Str("moderate".to_string()));
                a.insert("threshold_mutations".to_string(), JsonValue::Array(Vec::new()));
                a.insert("base_text".to_string(), JsonValue::Str(b_text.clone()));
                amendments.push(JsonValue::Object(a));
            }
            (Some((b_text, _)), Some((h_text, h_auth))) if b_text == h_text => {
                unchanged += 1;
            }
            (Some((b_text, _)), Some((h_text, h_auth))) => {
                modified += 1;
                let bm = extract_modals(b_text);
                let hm = extract_modals(h_text);
                let mut modal_shift: Option<String> = None;
                let mut severity = "minor";
                if let (Some(b_first), Some(h_first)) = (bm.first(), hm.first()) {
                    if b_first != h_first {
                        modal_shift_count += 1;
                        modal_shift = Some(format!("{b_first} -> {h_first}"));
                        severity = if modal_rank(h_first) > modal_rank(b_first) {
                            "critical"
                        } else {
                            "moderate"
                        };
                    }
                }
                let bn = extract_numbers(b_text);
                let hn = extract_numbers(h_text);
                let mut muts: Vec<JsonValue> = Vec::new();
                for (b_num, h_num) in bn.iter().zip(hn.iter()) {
                    if b_num != h_num {
                        threshold_mutation_count += 1;
                        muts.push(JsonValue::Str(format!("{b_num} -> {h_num}")));
                        if severity == "minor" {
                            severity = "moderate";
                        }
                    }
                }

                let mut a = BTreeMap::new();
                a.insert("clause_id".to_string(), JsonValue::Str(id.clone()));
                a.insert("change_type".to_string(), JsonValue::Str("modified".to_string()));
                a.insert("blame_author".to_string(), JsonValue::Str(h_auth.clone()));
                a.insert(
                    "modal_shift".to_string(),
                    modal_shift.map(JsonValue::Str).unwrap_or(JsonValue::Null),
                );
                a.insert("severity".to_string(), JsonValue::Str(severity.to_string()));
                a.insert("threshold_mutations".to_string(), JsonValue::Array(muts));
                amendments.push(JsonValue::Object(a));
            }
            (None, None) => {}
        }
    }

    let mut summary = BTreeMap::new();
    summary.insert("total_base".to_string(), JsonValue::Int(base_map.len() as i64));
    summary.insert("total_head".to_string(), JsonValue::Int(head_map.len() as i64));
    summary.insert("added".to_string(), JsonValue::Int(added));
    summary.insert("removed".to_string(), JsonValue::Int(removed));
    summary.insert("modified".to_string(), JsonValue::Int(modified));
    summary.insert("unchanged".to_string(), JsonValue::Int(unchanged));
    summary.insert("modal_shift_count".to_string(), JsonValue::Int(modal_shift_count));
    summary.insert(
        "threshold_mutation_count".to_string(),
        JsonValue::Int(threshold_mutation_count),
    );

    let mut out = BTreeMap::new();
    out.insert("summary".to_string(), JsonValue::Object(summary));
    out.insert("amendments".to_string(), JsonValue::Array(amendments));
    JsonValue::Object(out)
}

pub fn is_valid_doi(doi: &str) -> bool {
    let trimmed = doi.trim();
    let core = if trimmed.to_ascii_lowercase().starts_with("doi:") {
        trimmed[4..].trim()
    } else {
        trimmed
    };
    if !core.starts_with("10.") {
        return false;
    }
    let rest = &core[3..];
    let Some(slash) = rest.find('/') else {
        return false;
    };
    let registrant = &rest[..slash];
    let suffix = &rest[slash + 1..];
    (4..=9).contains(&registrant.len())
        && registrant.chars().all(|c| c.is_ascii_digit())
        && !suffix.is_empty()
        && !suffix.chars().any(|c| c.is_whitespace())
}

pub fn is_valid_isbn(raw: &str) -> bool {
    let clean: String = raw
        .chars()
        .filter(|c| c.is_ascii_digit() || *c == 'X' || *c == 'x')
        .map(|c| c.to_ascii_uppercase())
        .collect();
    if clean.len() == 10 {
        let mut sum = 0i32;
        for (idx, ch) in clean.chars().enumerate() {
            let val = if ch == 'X' && idx == 9 {
                10
            } else if let Some(d) = ch.to_digit(10) {
                d as i32
            } else {
                return false;
            };
            sum += (10 - idx as i32) * val;
        }
        return sum % 11 == 0;
    }
    if clean.len() == 13 && clean.chars().all(|c| c.is_ascii_digit()) {
        let mut sum = 0i32;
        for (idx, ch) in clean.chars().enumerate() {
            let d = ch.to_digit(10).unwrap() as i32;
            sum += if idx % 2 == 0 { d } else { d * 3 };
        }
        return sum % 10 == 0;
    }
    false
}

pub fn is_valid_issn(raw: &str) -> bool {
    let clean: String = raw
        .chars()
        .filter(|c| c.is_ascii_digit() || *c == 'X' || *c == 'x')
        .map(|c| c.to_ascii_uppercase())
        .collect();
    if clean.len() != 8 {
        return false;
    }
    let mut sum = 0i32;
    for (idx, ch) in clean.chars().enumerate() {
        let val = if ch == 'X' && idx == 7 {
            10
        } else if let Some(d) = ch.to_digit(10) {
            d as i32
        } else {
            return false;
        };
        sum += (8 - idx as i32) * val;
    }
    sum % 11 == 0
}

fn extract_dois(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let bytes = text.as_bytes();
    let mut i = 0usize;
    while i + 3 < bytes.len() {
        if &bytes[i..i + 3] == b"10."
            && (i == 0 || !bytes[i - 1].is_ascii_alphanumeric())
        {
            let start = i;
            while i < bytes.len()
                && !bytes[i].is_ascii_whitespace()
                && !matches!(bytes[i], b']' | b')' | b'}' | b',' | b';' | b'"' | b'\'')
            {
                i += 1;
            }
            let cand = text[start..i].trim_end_matches('.');
            out.push(cand.to_string());
            continue;
        }
        i += 1;
    }
    out
}

fn extract_prefixed_codes(text: &str, prefix_upper: &str) -> Vec<String> {
    let mut out = Vec::new();
    let chars: Vec<char> = text.chars().collect();
    let plen = prefix_upper.len();
    let mut i = 0usize;
    while i + plen <= chars.len() {
        let slice: String = chars[i..i + plen].iter().collect();
        if slice.to_ascii_uppercase() == prefix_upper {
            let mut j = i + plen;
            while j < chars.len() && matches!(chars[j], ':' | ' ' | '\t' | '-') {
                j += 1;
            }
            let start = j;
            while j < chars.len()
                && (chars[j].is_ascii_digit() || matches!(chars[j], '-' | 'X' | 'x'))
            {
                j += 1;
            }
            if j > start {
                let raw: String = chars[start..j].iter().collect();
                out.push(raw.trim_matches('-').to_string());
            }
            i = j;
            continue;
        }
        i += 1;
    }
    out
}

fn extract_domains(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut rest = text;
    while let Some(pos) = rest.find("http") {
        let sub = &rest[pos..];
        let after = if sub.starts_with("https://") {
            &sub[8..]
        } else if sub.starts_with("http://") {
            &sub[7..]
        } else {
            rest = &sub[4..];
            continue;
        };
        let end = after
            .find(|c: char| c == '/' || c.is_whitespace() || matches!(c, ')' | ']' | '>' | '"' | '\'' | ','))
            .unwrap_or(after.len());
        let host = after[..end].to_ascii_lowercase();
        if !host.is_empty() {
            out.push(host);
        }
        rest = &after[end..];
    }
    out
}

pub fn audit_bibliographic_citations(
    text: &str,
    allow_domains: &[String],
    block_domains: &[String],
) -> JsonValue {
    let dois = extract_dois(text);
    let isbns = extract_prefixed_codes(text, "ISBN");
    let issns = extract_prefixed_codes(text, "ISSN");
    let domains = extract_domains(text);

    let mut seen_cites: BTreeSet<String> = BTreeSet::new();
    let mut duplicate_citations: BTreeSet<String> = BTreeSet::new();

    let mut valid_dois = 0i64;
    let mut invalid_dois: Vec<JsonValue> = Vec::new();
    for d in &dois {
        let key = format!("doi:{}", d.to_ascii_lowercase());
        if !seen_cites.insert(key.clone()) {
            duplicate_citations.insert(key);
        }
        if is_valid_doi(d) {
            valid_dois += 1;
        } else {
            invalid_dois.push(JsonValue::Str(d.clone()));
        }
    }

    let mut valid_isbns = 0i64;
    let mut invalid_isbns: Vec<JsonValue> = Vec::new();
    for b in &isbns {
        let key = format!("isbn:{}", b.to_ascii_uppercase());
        if !seen_cites.insert(key.clone()) {
            duplicate_citations.insert(key);
        }
        if is_valid_isbn(b) {
            valid_isbns += 1;
        } else {
            invalid_isbns.push(JsonValue::Str(b.clone()));
        }
    }

    let mut valid_issns = 0i64;
    let mut invalid_issns: Vec<JsonValue> = Vec::new();
    for s in &issns {
        let key = format!("issn:{}", s.to_ascii_uppercase());
        if !seen_cites.insert(key.clone()) {
            duplicate_citations.insert(key);
        }
        if is_valid_issn(s) {
            valid_issns += 1;
        } else {
            invalid_issns.push(JsonValue::Str(s.clone()));
        }
    }

    let allow_set: BTreeSet<String> = allow_domains.iter().map(|s| s.to_ascii_lowercase()).collect();
    let block_set: BTreeSet<String> = block_domains.iter().map(|s| s.to_ascii_lowercase()).collect();
    let mut blocked: BTreeSet<String> = BTreeSet::new();
    let mut unlisted: BTreeSet<String> = BTreeSet::new();

    for dom in &domains {
        if block_set.contains(dom) {
            blocked.insert(dom.clone());
        } else if !allow_set.is_empty() && !allow_set.contains(dom) {
            unlisted.insert(dom.clone());
        }
    }

    let ok = invalid_dois.is_empty()
        && invalid_isbns.is_empty()
        && invalid_issns.is_empty()
        && blocked.is_empty()
        && unlisted.is_empty();

    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(ok));
    out.insert("doi_count".to_string(), JsonValue::Int(dois.len() as i64));
    out.insert("valid_dois".to_string(), JsonValue::Int(valid_dois));
    out.insert("invalid_dois".to_string(), JsonValue::Array(invalid_dois));
    out.insert("isbn_count".to_string(), JsonValue::Int(isbns.len() as i64));
    out.insert("valid_isbns".to_string(), JsonValue::Int(valid_isbns));
    out.insert("invalid_isbns".to_string(), JsonValue::Array(invalid_isbns));
    out.insert("issn_count".to_string(), JsonValue::Int(issns.len() as i64));
    out.insert("valid_issns".to_string(), JsonValue::Int(valid_issns));
    out.insert("invalid_issns".to_string(), JsonValue::Array(invalid_issns));
    out.insert(
        "duplicate_citations".to_string(),
        JsonValue::Array(duplicate_citations.into_iter().map(JsonValue::Str).collect()),
    );
    out.insert(
        "blocked_domains".to_string(),
        JsonValue::Array(blocked.into_iter().map(JsonValue::Str).collect()),
    );
    out.insert(
        "unlisted_domains".to_string(),
        JsonValue::Array(unlisted.into_iter().map(JsonValue::Str).collect()),
    );
    out.insert("domain_count".to_string(), JsonValue::Int(domains.len() as i64));
    JsonValue::Object(out)
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut m = BTreeMap::new();
    m.insert("ok".to_string(), JsonValue::Bool(true));
    m.insert("result".to_string(), result);
    JsonValue::Object(m)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut m = BTreeMap::new();
    m.insert("ok".to_string(), JsonValue::Bool(false));
    m.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(m)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(map) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let op = map.get("op").and_then(|v| v.as_str()).unwrap_or("");
    let payload = map.get("payload").and_then(|v| v.as_object());

    match op {
        "ping" => {
            let mut res = BTreeMap::new();
            res.insert("worker".to_string(), JsonValue::Str("lex-blame-worker".to_string()));
            res.insert("version".to_string(), JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()));
            res.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            ok_response(JsonValue::Object(res))
        }
        "diff_lex_amendments" => {
            let base = payload
                .and_then(|p| p.get("base_clauses"))
                .and_then(|v| v.as_array())
                .unwrap_or(&[]);
            let head = payload
                .and_then(|p| p.get("head_clauses"))
                .and_then(|v| v.as_array())
                .unwrap_or(&[]);
            ok_response(diff_lex_amendments(base, head))
        }
        "audit_bibliographic_citations" => {
            let text = payload
                .and_then(|p| p.get("text"))
                .and_then(|v| v.as_str())
                .unwrap_or("");
            let allow: Vec<String> = payload
                .and_then(|p| p.get("allow_domains"))
                .and_then(|v| v.as_array())
                .unwrap_or(&[])
                .iter()
                .filter_map(|v| v.as_str().map(String::from))
                .collect();
            let block: Vec<String> = payload
                .and_then(|p| p.get("block_domains"))
                .and_then(|v| v.as_array())
                .unwrap_or(&[])
                .iter()
                .filter_map(|v| v.as_str().map(String::from))
                .collect();
            ok_response(audit_bibliographic_citations(text, &allow, &block))
        }
        "validate_doi" => {
            let doi = payload
                .and_then(|p| p.get("doi"))
                .and_then(|v| v.as_str())
                .unwrap_or("");
            let mut res = BTreeMap::new();
            res.insert("doi".to_string(), JsonValue::Str(doi.to_string()));
            res.insert("valid".to_string(), JsonValue::Bool(is_valid_doi(doi)));
            ok_response(JsonValue::Object(res))
        }
        "verify_isbn" => {
            let isbn = payload
                .and_then(|p| p.get("isbn"))
                .and_then(|v| v.as_str())
                .unwrap_or("");
            let mut res = BTreeMap::new();
            res.insert("isbn".to_string(), JsonValue::Str(isbn.to_string()));
            res.insert("valid".to_string(), JsonValue::Bool(is_valid_isbn(isbn)));
            ok_response(JsonValue::Object(res))
        }
        "verify_issn" => {
            let issn = payload
                .and_then(|p| p.get("issn"))
                .and_then(|v| v.as_str())
                .unwrap_or("");
            let mut res = BTreeMap::new();
            res.insert("issn".to_string(), JsonValue::Str(issn.to_string()));
            res.insert("valid".to_string(), JsonValue::Bool(is_valid_issn(issn)));
            ok_response(JsonValue::Object(res))
        }
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_lex_amendments_modal_and_threshold() {
        let mut b = BTreeMap::new();
        b.insert("id".to_string(), JsonValue::Str("sec-1".to_string()));
        b.insert("text".to_string(), JsonValue::Str("Vendors MAY retain logs for 30 days.".to_string()));
        b.insert("author".to_string(), JsonValue::Str("alice".to_string()));

        let mut h = BTreeMap::new();
        h.insert("id".to_string(), JsonValue::Str("sec-1".to_string()));
        h.insert("text".to_string(), JsonValue::Str("Vendors SHALL retain logs for 14 days.".to_string()));
        h.insert("author".to_string(), JsonValue::Str("bob".to_string()));

        let res = diff_lex_amendments(&[JsonValue::Object(b)], &[JsonValue::Object(h)]);
        let sum = res.as_object().unwrap()["summary"].as_object().unwrap();
        assert_eq!(sum["modal_shift_count"].as_i64(), Some(1));
        assert_eq!(sum["threshold_mutation_count"].as_i64(), Some(1));
    }

    #[test]
    fn test_citations_doi_isbn_issn() {
        assert!(is_valid_doi("10.1000/182"));
        assert!(!is_valid_doi("10.12/bad"));
        assert!(is_valid_isbn("978-0-306-40615-7"));
        assert!(is_valid_isbn("0-306-40615-2"));
        assert!(!is_valid_isbn("978-0-306-40615-0"));
        assert!(is_valid_issn("0378-5955"));
        assert!(!is_valid_issn("0378-5950"));

        let doc = "See 10.1000/182 and ISBN 978-0-306-40615-7 and ISSN 0378-5955 at https://eur-lex.europa.eu/eli";
        let res = audit_bibliographic_citations(
            doc,
            &["eur-lex.europa.eu".to_string()],
            &["spam.example".to_string()],
        );
        assert_eq!(res.as_object().unwrap()["ok"], JsonValue::Bool(true));
    }
}
