fn main() {
    let names = vec![
        String::from("ann"),
        String::from("christina"),
        String::from("bob"),
        String::from("dominic"),
    ];

    let mut short = Vec::new();
    let mut long = Vec::new();

    // for name in names 는 names.into_iter()를 호출한다: 벡터를 소비하며 원소를 하나씩 넘겨준다
    for name in names {
        if name.len() <= 3 {
            short.push(name); // 원소의 소유권이 short로 이동한다 (복사 없음)
        } else {
            long.push(name);
        }
    }

    // 인덱스 범위로 반복하면 벡터는 소비되지 않는다
    for i in 0..short.len() {
        println!("short[{}] = {}", i, short[i]);
    }
    println!("short = {:?}", short);
    println!("long = {:?}", long);
}
