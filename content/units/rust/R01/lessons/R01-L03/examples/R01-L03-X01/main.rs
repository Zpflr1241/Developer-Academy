// 이 강의의 MIR, LLVM IR, 어셈블리 발췌는 모두 이 프로그램을 컴파일해서 얻었다.
// 곱셈 한 번과 출력 한 번뿐인 작은 프로그램이지만 컴파일러의 모든 단계를 거친다.
fn main() {
    let width = 6;
    let height = 7;
    let area = width * height;
    println!("area = {}", area);
}
