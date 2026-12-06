fn register(name: String) -> usize {
    println!("등록: {}", name);
    name.len()
}

fn main() {
    let title = String::from("rust");
    let size = register(title);
    println!("{}의 길이는 {}", title, size);
}
