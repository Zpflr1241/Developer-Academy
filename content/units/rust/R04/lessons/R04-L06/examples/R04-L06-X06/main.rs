fn archive(line: String) {
    println!("보관: {}", line);
}

fn main() {
    let line = String::from("log");

    for round in 0..3 {
        println!("{}번째 반복", round);
        archive(line);
    }
}
