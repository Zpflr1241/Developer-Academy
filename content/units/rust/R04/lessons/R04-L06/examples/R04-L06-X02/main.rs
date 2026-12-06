fn main() {
    let mut names = vec![
        String::from("ann"),
        String::from("bob"),
        String::from("cid"),
        String::from("dot"),
        String::from("eve"),
    ];

    // remove: 꺼내고 뒤 원소를 한 칸씩 당긴다 (순서 유지, O(n))
    let removed = names.remove(1);
    println!("remove(1)      -> {:<6} 남은 것 {:?}", removed, names);

    // swap_remove: 꺼낸 자리에 마지막 원소를 옮긴다 (순서 깨짐, O(1))
    let swapped = names.swap_remove(0);
    println!("swap_remove(0) -> {:<6} 남은 것 {:?}", swapped, names);

    // pop: 마지막 원소를 꺼낸다. 비어 있을 수 있으므로 Option으로 돌려준다 (R07)
    let last = names.pop();
    println!("pop()          -> {:<6?} 남은 것 {:?}", last, names);

    // clone: 원소를 꺼내지 않고 사본을 만든다 (힙 복사 비용)
    let copy = names[1].clone();
    println!("clone of [1]   -> {:<6} 남은 것 {:?}", copy, names);

    // mem::take: 빈 String을 대신 넣고 원래 값을 가져온다 (&mut는 R05에서 다룬다)
    let taken = std::mem::take(&mut names[0]);
    println!("take([0])      -> {:<6} 남은 것 {:?}", taken, names);
}
