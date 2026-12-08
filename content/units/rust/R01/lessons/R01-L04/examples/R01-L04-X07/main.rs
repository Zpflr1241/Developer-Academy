fn main() {
    let item = "연필";
    let price = 800;
    let count = 3;
    // 느낌표가 빠졌다
    println("{} {}개", item, count);
    // 자리는 세 개인데 인자는 두 개다
    println!("{}의 단가는 {}원, 재고는 {}개", item, price);
    println!("확인 끝");
}
