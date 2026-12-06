fn main() {
    let words = vec![
        String::from("one"),
        String::from("two"),
        String::from("three"),
        String::from("four"),
        String::from("five"),
    ];

    let mut groups: Vec<Vec<String>> = Vec::new();
    let mut current: Vec<String> = Vec::new();

    for word in words {
        current.push(word);
        if current.len() == 2 {
            groups.push(current); // current를 groups 안으로 이동
            current = Vec::new(); // 같은 경로에서 새 값을 넣어 다시 쓸 수 있게 한다
        }
    }

    // 남은 원소가 있을 때만 이동한다. 이후 current를 쓰지 않으므로 문제없다
    if !current.is_empty() {
        groups.push(current);
    }

    println!("그룹 수: {}", groups.len());
    println!("{:?}", groups);
}
