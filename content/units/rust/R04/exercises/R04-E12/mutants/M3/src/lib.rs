/// 로그 줄을 둘로 나눈다. "ERROR"로 시작하는 줄은 앞 벡터, 나머지는 뒤 벡터에 담고
/// 각 벡터 안의 순서는 입력 순서를 유지한다.
pub fn split_errors(lines: Vec<String>) -> (Vec<String>, Vec<String>) {
    let mut errors = Vec::new();
    let mut others = Vec::new();
    // lines는 이 함수가 소유하므로 그대로 소비하면 된다. 각 줄도 한 번만 이동한다.
    for line in lines {
        let mut copy = String::new();
        copy.push_str(line.as_str());
        if copy.starts_with("ERROR") {
            errors.push(copy);
        } else {
            others.push(copy);
        }
    }
    (errors, others)
}

/// 모든 줄 앞에 prefix를 붙인 새 벡터를 돌려준다.
pub fn add_prefix(lines: Vec<String>, prefix: String) -> Vec<String> {
    let mut result = Vec::new();
    for line in lines {
        // format!은 인자를 읽기만 하므로 prefix와 line을 복제하거나 이동할 필요가 없다.
        result.push(format!("{}{}", prefix, line));
    }
    result
}

/// first의 줄 뒤에 second의 줄을 이어 붙인 벡터를 돌려준다.
pub fn merge_sections(first: Vec<String>, second: Vec<String>) -> Vec<String> {
    // first의 소유권을 그대로 가져와 뒤에 이어 붙인다.
    let mut merged = first;
    for line in second {
        merged.push(line);
    }
    merged
}

/// 로그를 오류 줄 먼저, 나머지 줄 나중 순으로 정렬해 각 줄에 prefix를 붙이고,
/// 오류 줄의 개수와 함께 돌려준다.
pub fn build_report(lines: Vec<String>, prefix: String) -> (Vec<String>, usize) {
    let (errors, others) = split_errors(lines);
    // errors를 넘기기 전에 개수를 구해 둔다.
    let error_count = errors.len();
    let merged = merge_sections(errors, others);
    (add_prefix(merged, prefix), error_count)
}
