fn double(x: i32) -> i32 {
    x * 2
}

fn main() {
    // 정수: 대입과 인자 전달 모두 비트 복사다
    let a: i32 = 21;
    let b = a;
    println!("a = {}, b = {}, double(a) = {}, 그 뒤 a = {}", a, b, double(a), a);

    // Copy 원소로만 이루어진 튜플과 배열도 Copy다
    let point = (3, 4.5, 'z', true);
    let copied = point;
    println!("point = {:?}, copied = {:?}", point, copied);

    let original = [1, 2, 3];
    let mut changed = original; // 배열 전체가 복사된다
    changed[0] = 100;
    println!("original = {:?}, changed = {:?}", original, changed);
}
