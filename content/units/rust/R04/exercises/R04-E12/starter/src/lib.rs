/// 로그 줄을 둘로 나눈다. "ERROR"로 시작하는 줄은 앞 벡터, 나머지는 뒤 벡터에 담고
/// 각 벡터 안의 순서는 입력 순서를 유지한다.
pub fn split_errors(lines: Vec<String>) -> (Vec<String>, Vec<String>) {
    let mut errors = Vec::new();
    let mut others = Vec::new();
    for line in lines.clone() {
        if line.starts_with("ERROR") {
            errors.push(line.clone());
        } else {
            others.push(line.clone());
        }
    }
    (errors, others)
}

/// 모든 줄 앞에 prefix를 붙인 새 벡터를 돌려준다.
pub fn add_prefix(lines: Vec<String>, prefix: String) -> Vec<String> {
    let mut result = Vec::new();
    for line in lines {
        let p = prefix.clone();
        result.push(format!("{}{}", p, line.clone()));
    }
    result
}

/// first의 줄 뒤에 second의 줄을 이어 붙인 벡터를 돌려준다.
pub fn merge_sections(first: Vec<String>, second: Vec<String>) -> Vec<String> {
    let mut merged = first.clone();
    for line in second {
        merged.push(line);
    }
    merged
}

/// 로그를 오류 줄 먼저, 나머지 줄 나중 순으로 정렬해 각 줄에 prefix를 붙이고,
/// 오류 줄의 개수와 함께 돌려준다.
pub fn build_report(lines: Vec<String>, prefix: String) -> (Vec<String>, usize) {
    let (errors, others) = split_errors(lines.clone());
    let merged = merge_sections(errors.clone(), others);
    let error_count = errors.len();
    (add_prefix(merged, prefix), error_count)
}
