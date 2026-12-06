use std::io::{self, BufRead};

// 입출력 부분은 주어진 그대로 사용한다. (참조와 Result 처리는 이후 단원에서 배운다.)
fn read_lines() -> Vec<String> {
    let stdin = io::stdin();
    let mut lines = Vec::new();
    for line in stdin.lock().lines() {
        lines.push(line.unwrap());
    }
    lines
}

fn print_lines(lines: Vec<String>) {
    for line in lines {
        println!("{}", line);
    }
}

/// 단계 1: 각 줄의 앞뒤 공백을 지우고, 지운 뒤 빈 줄이 된 것은 버린다.
fn trim_and_drop_empty(lines: Vec<String>) -> Vec<String> {
    let mut result = Vec::new();
    for line in lines {
        let trimmed = line.trim_start().to_string();
        if !trimmed.is_empty() {
            result.push(trimmed);
        }
    }
    result
}

/// 단계 2: 각 줄을 대문자로 바꾼다.
fn to_uppercase_lines(lines: Vec<String>) -> Vec<String> {
    let mut result = Vec::new();
    for line in lines {
        result.push(line.to_uppercase());
    }
    result
}

/// 단계 3: 각 줄을 "1: [내용]", "2: [내용]" 처럼 1부터 시작하는 번호를 붙이고 내용을 대괄호로 감싼다.
fn add_line_numbers(lines: Vec<String>) -> Vec<String> {
    let mut result = Vec::new();
    let mut number = 1;
    for line in lines {
        result.push(format!("{}: [{}]", number, line));
        number += 1;
    }
    result
}

fn main() {
    let lines = read_lines();

    // 세 단계를 순서대로 연결해 result를 만든다. 각 단계가 소유권을 받아 새 벡터를 돌려준다.
    let cleaned = trim_and_drop_empty(lines);
    let upper = to_uppercase_lines(cleaned);
    let result = add_line_numbers(upper);

    // 아래 출력 부분도 주어진 그대로 사용한다.
    let count = result.len();
    print_lines(result);
    println!("총 {}줄", count);
}
