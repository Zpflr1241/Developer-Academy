// 명령행 인자의 개수는 실행할 때 정해진다. 컴파일러는 이 값을 미리 알 수 없다.
// std::env::args().count()는 프로그램 이름까지 포함한 인자 개수를 돌려준다.
// 이 플랫폼은 인자 없이 실행하므로 count는 1이다. 여기서는 주어진 형태를 그대로 사용한다.
fn main() {
    let count = std::env::args().count();
    println!("count = {}", count);

    // 고정 길이 배열: 원소 3개, 유효한 인덱스는 0, 1, 2 (배열은 R02에서 다룬다)
    let scores = [70, 85, 90];

    // 인덱스와 제수가 실행 시점의 값에 달려 있다
    let index = count + 1; // 인자 없이 실행하면 2
    let divisor = count + 1; // 인자 없이 실행하면 2

    // 컴파일러는 이 두 줄을 거부하지 못한다. 대신 실행 파일에 검사 코드를 넣는다.
    println!("scores[{}] = {}", index, scores[index]);
    println!("100 / {} = {}", divisor, 100 / divisor);
}
