// 문제에서 주어지는 것과 같은 형태의 함수 시그니처
// pub fn 이름(매개변수: 타입, ...) -> 반환 타입
pub fn rect_area(width: i64, height: i64) -> i64 {
    width * height // 세미콜론 없는 마지막 식의 값이 반환값이 된다
}

pub fn rect_perimeter(width: i64, height: i64) -> i64 {
    (width + height) * 2
}

fn main() {
    // 테스트 함수 안에서 하는 일을 main에서 그대로 해 본다
    assert_eq!(rect_area(3, 4), 12);
    assert_eq!(rect_perimeter(3, 4), 14, "가로 3, 세로 4의 둘레");
    assert_ne!(rect_area(2, 3), 0);
    assert!(rect_perimeter(5, 5) > rect_area(1, 1));
    // 단언이 통과하면 아무것도 출력하지 않고 다음 줄로 넘어간다
    println!("단언 4개가 모두 통과했다");

    let area = rect_area(3, 4);
    println!("rect_area(3, 4) = {area}");
    println!("rect_perimeter(3, 4) = {}", rect_perimeter(3, 4));
}
