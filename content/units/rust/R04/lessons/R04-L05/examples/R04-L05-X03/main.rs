// 각 단계는 Vec<String>의 소유권을 받아 새 Vec<String>을 돌려준다
fn trim_all(lines: Vec<String>) -> Vec<String> {
    let mut out = Vec::with_capacity(lines.len());
    for line in lines {
        out.push(line.trim().to_string()); // 다듬은 내용으로 새 String을 만든다
    }
    out
}

fn drop_blank(lines: Vec<String>) -> Vec<String> {
    let mut out = Vec::with_capacity(lines.len());
    for line in lines {
        if !line.is_empty() {
            out.push(line); // 복사 없이 원소의 소유권만 옮긴다
        }
    }
    out
}

fn number(lines: Vec<String>) -> Vec<String> {
    let mut out = Vec::with_capacity(lines.len());
    let mut n = 1;
    for line in lines {
        out.push(format!("{}. {}", n, line));
        n += 1;
    }
    out
}

fn main() {
    let raw = vec![
        String::from("  첫째 줄  "),
        String::from("   "),
        String::from("둘째 줄"),
        String::from(""),
        String::from("\t셋째 줄"),
    ];
    println!("입력 줄 수: {}", raw.len());

    let result = number(drop_blank(trim_all(raw)));

    println!("출력 줄 수: {}", result.len());
    for i in 0..result.len() {
        println!("{}", result[i]);
    }
}
