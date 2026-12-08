fn add_tax(price: i32) -> i32 {
    price + price / 10;
}

fn main() {
    println!("{}", add_tax(1000));
}
