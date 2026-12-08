fn main() {
    let pair = (0, 7);
    // let 은 반박 불가능한 패턴만 받는다. 첫 값이 0 이라는 조건은 일치하지 않을 수 있다.
    let (0, y) = pair;
    println!("y={y}");
}
