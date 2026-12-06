use std::io::Read;

fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).unwrap();
    let mut sum: i32 = 0;
    for t in input.split_whitespace() {
        sum += t.parse::<i32>().unwrap();
    }
    println!("{}", sum);
}
