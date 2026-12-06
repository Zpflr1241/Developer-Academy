use std::mem::size_of;

fn main() {
    // 같은 4096바이트 배열을 스택에 직접 두는 경우와 Box로 힙에 두는 경우
    let on_stack: [u8; 4096] = [7; 4096];
    let on_heap: Box<[u8; 4096]> = Box::new([9; 4096]);

    println!("[u8; 4096] 변수     : {} 바이트", size_of::<[u8; 4096]>());
    println!("Box<[u8; 4096]> 변수: {} 바이트", size_of::<Box<[u8; 4096]>>());

    // 사용하는 방법은 거의 같다: 인덱스로 읽고, 길이를 묻는다
    println!("on_stack[100] = {}, on_heap[100] = {}", on_stack[100], on_heap[100]);
    println!("on_heap.len() = {}", on_heap.len());

    // 정수 하나도 Box에 넣을 수 있다. 스택에는 포인터 하나만 남는다
    let boxed = Box::new(2026_i32);
    println!("boxed = {}", boxed);
} // 여기서 boxed, on_heap이 해제되며 각자의 힙 메모리도 반납된다
