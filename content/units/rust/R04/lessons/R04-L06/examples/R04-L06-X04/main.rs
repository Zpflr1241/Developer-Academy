fn main() {
    let names = vec![String::from("ann"), String::from("bob")];

    // 인덱스 표현식에서 String을 꺼내 새 변수의 소유로 만들려 한다
    let first = names[0];
    println!("{} / 원소 수 {}", first, names.len());
}
