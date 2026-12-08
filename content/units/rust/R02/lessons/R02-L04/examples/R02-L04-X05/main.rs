fn area(side: i32) -> i32 {
    side * side
}

fn area(w: i32, h: i32) -> i32 {
    w * h
}

fn main() {
    println!("{}", area(3));
}
