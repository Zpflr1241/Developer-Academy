fn main() {
    let original = String::from("소유권");

    // 이동 전에 힙 버퍼의 시작 주소와 길이·용량을 기록해 둔다 (주소 값 자체는 출력하지 않는다)
    let heap_start = original.as_ptr();
    let len_before = original.len();
    let cap_before = original.capacity();

    let moved = original; // Move: 스택의 (포인터, 길이, 용량)만 복사된다

    println!("moved = {}", moved);
    println!("같은 힙 버퍼를 가리키는가: {}", moved.as_ptr() == heap_start);
    println!("길이가 같은가: {}", moved.len() == len_before);
    println!("용량이 같은가: {}", moved.capacity() == cap_before);
}
