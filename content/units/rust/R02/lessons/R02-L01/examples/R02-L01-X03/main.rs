// const: 타입 표기가 필수이고 컴파일 시점에 계산되는 상수 식만 쓸 수 있다
const SECONDS_PER_HOUR: u32 = 60 * 60;
const MAX_RETRY: u8 = 3;
// static: 프로그램 전체에서 하나의 메모리 위치를 가진다
static LIMIT: u32 = 1000;

fn main() {
    // const는 함수 안에서도 선언할 수 있다
    const DAYS_PER_WEEK: u32 = 7;
    let week_seconds = SECONDS_PER_HOUR * 24 * DAYS_PER_WEEK;
    println!("{} {}", LIMIT, MAX_RETRY);
    println!("1시간 = {}초, 1주 = {}초", SECONDS_PER_HOUR, week_seconds);

    // 선언만 하고 나중에 한 번 대입: 모든 경로에서 초기화되면 mut가 필요 없다
    let label;
    label = "초기화 완료";
    println!("{}", label);

    // 쓰지 않을 값은 밑줄로 시작하는 이름을 붙여 경고를 피한다
    let _unused = 7;
}
