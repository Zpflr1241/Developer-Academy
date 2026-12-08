// R01-L03-X02와 같은 모양에서 인덱스만 한 칸 늘렸다.
// 이 플랫폼은 인자 없이 실행하므로 count는 1이고 index는 3이 된다.
fn main() {
    let count = std::env::args().count();
    let scores = [70, 85, 90];
    let index = count + 2; // 실행해 보기 전에는 값을 모른다

    println!("index = {}", index);
    // 유효한 인덱스는 0, 1, 2뿐이다. 실행 중 검사에 걸려 panic이 일어난다.
    println!("scores[{}] = {}", index, scores[index]);
    println!("이 줄은 출력되지 않는다");
}
