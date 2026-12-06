fn main() {
    let names = vec![String::from("ann"), String::from("bob")];

    for name in names {
        println!("이름: {}", name);
    }

    // 반복이 끝난 뒤 벡터를 다시 쓰려 한다
    println!("원소 수: {}", names.len());
}
