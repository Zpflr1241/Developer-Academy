// 서로 다른 단계에서 걸리는 오류 세 개를 한 파일에 넣었다.
// rustc가 어떤 순서로 보고하는지 소스의 줄 순서와 비교해 본다.
fn main() {
    let count: i32 = "three"; // 타입 검사: 문자열을 i32 변수에 넣는다
    let total = cnt + 1; // 이름 해석: cnt라는 이름은 선언된 적이 없다
    println!("{}", total) // 구문 분석: 문장 끝의 세미콜론이 없다
    println!("{}", count);
}
