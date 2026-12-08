fn main() {
    // 기본은 불변: 한 번 묶은 값은 바뀌지 않는다
    let base = 100;
    println!("base = {}", base);

    // mut를 붙여야 같은 변수의 값을 바꿀 수 있다
    let mut total = base;
    println!("total = {}", total);
    total += 25;
    total = total * 2;
    println!("total = {}", total);

    // 같은 이름으로 다시 let: 새 변수가 만들어지고 이전 변수는 가려진다
    let total = total + 1;
    println!("shadowed total = {}", total);
    println!("base = {}", base);
}
