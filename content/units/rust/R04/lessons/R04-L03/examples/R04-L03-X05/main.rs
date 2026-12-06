fn main() {
    let pair = (String::from("left"), String::from("right"));
    let left = pair.0; // pair.0만 이동

    // pair 전체를 다른 변수로 옮기려 한다
    let whole = pair;
    println!("{} {}", left, whole.1);
}
