use exercise::{add_prefix, build_report, merge_sections, split_errors};

fn strings(items: &[&str]) -> Vec<String> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.to_string());
    }
    result
}

/// ERROR로 시작하는 줄과 나머지 줄을 입력 순서대로 나눈다
#[test]
fn splits_error_lines_from_others() {
    let (errors, others) = split_errors(strings(&["INFO start", "ERROR disk", "WARN slow", "ERROR net"]));
    assert_eq!(errors, strings(&["ERROR disk", "ERROR net"]));
    assert_eq!(others, strings(&["INFO start", "WARN slow"]));
}

/// 모든 줄 앞에 접두사를 붙인다
#[test]
fn adds_prefix_to_every_line() {
    assert_eq!(
        add_prefix(strings(&["a", "b"]), "> ".to_string()),
        strings(&["> a", "> b"])
    );
}

/// 앞 벡터의 줄 뒤에 뒤 벡터의 줄을 이어 붙인다
#[test]
fn merges_first_then_second() {
    assert_eq!(
        merge_sections(strings(&["1", "2"]), strings(&["3"])),
        strings(&["1", "2", "3"])
    );
}

/// 보고서는 오류 줄이 먼저 오고 오류 줄 개수를 함께 돌려준다
#[test]
fn builds_report_with_errors_first() {
    let lines = strings(&["INFO start", "ERROR disk", "WARN slow"]);
    let (report, error_count) = build_report(lines, "# ".to_string());
    assert_eq!(report, strings(&["# ERROR disk", "# INFO start", "# WARN slow"]));
    assert_eq!(error_count, 1);
}
