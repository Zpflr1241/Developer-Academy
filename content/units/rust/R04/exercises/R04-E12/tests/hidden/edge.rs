use exercise::{add_prefix, build_report, merge_sections, split_errors};

fn strings(items: &[&str]) -> Vec<String> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.to_string());
    }
    result
}

/// 각 문자열이 가진 힙 버퍼의 주소를 모은다 (비어 있지 않은 문자열만 사용한다)
fn buffer_addresses(items: &[String]) -> Vec<usize> {
    let mut result = Vec::new();
    for item in items {
        result.push(item.as_ptr() as usize);
    }
    result
}

fn assert_moved_not_copied(output: &[String], input_addresses: &[usize]) {
    for address in buffer_addresses(output) {
        assert!(
            input_addresses.contains(&address),
            "결과 문자열이 입력과 다른 힙 버퍼를 쓴다: 복제한 것으로 보인다"
        );
    }
}

/// 줄의 맨 앞이 ERROR일 때만 오류 줄이다
#[test]
fn only_leading_error_counts() {
    let (errors, others) = split_errors(strings(&["INFO no ERROR here", "error lower", " ERROR indented", "ERROR!"]));
    assert_eq!(errors, strings(&["ERROR!"]));
    assert_eq!(others, strings(&["INFO no ERROR here", "error lower", " ERROR indented"]));
}

/// 빈 입력과 빈 줄을 처리한다
#[test]
fn split_handles_empty_input_and_empty_line() {
    assert_eq!(split_errors(Vec::new()), (Vec::new(), Vec::new()));
    let (errors, others) = split_errors(strings(&["", "ERROR x", ""]));
    assert_eq!(errors, strings(&["ERROR x"]));
    assert_eq!(others, strings(&["", ""]));
}

/// 접두사가 비어 있으면 줄이 그대로이고 줄이 없으면 빈 벡터다
#[test]
fn prefix_edge_cases() {
    assert_eq!(add_prefix(strings(&["a"]), String::new()), strings(&["a"]));
    assert_eq!(add_prefix(Vec::new(), "x".to_string()), Vec::<String>::new());
    assert_eq!(add_prefix(strings(&["", "b"]), "-".to_string()), strings(&["-", "-b"]));
}

/// 한쪽이나 양쪽이 비어 있어도 합칠 수 있다
#[test]
fn merge_with_empty_sides() {
    assert_eq!(merge_sections(Vec::new(), strings(&["x"])), strings(&["x"]));
    assert_eq!(merge_sections(strings(&["x"]), Vec::new()), strings(&["x"]));
    assert_eq!(merge_sections(Vec::new(), Vec::new()), Vec::<String>::new());
}

/// 오류가 없으면 개수는 0이고 순서가 유지된다
#[test]
fn report_without_errors() {
    let (report, count) = build_report(strings(&["b", "a"]), "* ".to_string());
    assert_eq!(report, strings(&["* b", "* a"]));
    assert_eq!(count, 0);
}

/// 전부 오류면 개수는 전체 줄 수이고 다른 줄이 없다
#[test]
fn report_with_only_errors() {
    let (report, count) = build_report(strings(&["ERROR 1", "ERROR 2"]), "".to_string());
    assert_eq!(report, strings(&["ERROR 1", "ERROR 2"]));
    assert_eq!(count, 2);
}

/// 오류와 나머지가 섞여 있어도 각각의 입력 순서가 유지된다
#[test]
fn report_keeps_relative_order_in_each_group() {
    let lines = strings(&["INFO 1", "ERROR 1", "INFO 2", "ERROR 2", "WARN 1"]);
    let (report, count) = build_report(lines, "[x] ".to_string());
    assert_eq!(
        report,
        strings(&["[x] ERROR 1", "[x] ERROR 2", "[x] INFO 1", "[x] INFO 2", "[x] WARN 1"])
    );
    assert_eq!(count, 2);
}

/// 빈 입력이면 빈 보고서와 0을 돌려준다
#[test]
fn report_of_empty_input() {
    assert_eq!(build_report(Vec::new(), "p".to_string()), (Vec::new(), 0));
}

/// split_errors는 줄을 복제하지 않고 같은 힙 버퍼를 옮긴다
#[test]
fn split_moves_buffers_without_copying() {
    let lines = strings(&["ERROR one", "INFO two", "ERROR three", "WARN four"]);
    let before = buffer_addresses(&lines);
    let (errors, others) = split_errors(lines);
    assert_moved_not_copied(&errors, &before);
    assert_moved_not_copied(&others, &before);
}

/// merge_sections는 줄을 복제하지 않고 같은 힙 버퍼를 옮긴다
#[test]
fn merge_moves_buffers_without_copying() {
    let first = strings(&["alpha", "beta"]);
    let second = strings(&["gamma"]);
    let mut before = buffer_addresses(&first);
    before.extend(buffer_addresses(&second));
    let merged = merge_sections(first, second);
    assert_eq!(merged.len(), 3);
    assert_moved_not_copied(&merged, &before);
}
