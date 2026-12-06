fn main() {
    let s = String::from("hello");
    let t = s;
    println!("{}", t);
    let mut line = String::new();
    std::io::stdin().read_line(&mut line).unwrap();
    println!("{}", line.trim_end());
}
