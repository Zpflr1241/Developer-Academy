// 받은 벡터에 한 줄을 더해 되돌려 준다: 소유권이 호출자에게 돌아온다
fn add_line(mut lines: Vec<String>, line: String) -> Vec<String> {
    lines.push(line);
    lines
}

// 받은 벡터로 보고서 문자열을 만들고 벡터는 돌려주지 않는다: 소비하는 함수
fn into_report(lines: Vec<String>) -> String {
    format!("{}줄: {}", lines.len(), lines.join(" | "))
} // lines는 여기서 해제된다

fn main() {
    let lines = Vec::new();
    let lines = add_line(lines, String::from("부팅"));
    let lines = add_line(lines, String::from("설정 읽기"));
    let lines = add_line(lines, String::from("서버 시작"));
    println!("현재 줄 수: {}", lines.len());

    let report = into_report(lines);
    println!("{}", report);
}
