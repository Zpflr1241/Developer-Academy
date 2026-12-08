fn main() {
    let name = "ferris";
    let score = 87;
    let ratio = 1.0;

    // {}는 사람에게 보여 주는 표시(Display), {:?}는 개발자용 표시(Debug)
    println!("Display: {} / {}", name, ratio);
    println!("Debug  : {:?} / {:?}", name, ratio);

    // 위치 인자: 번호로 같은 인자를 여러 번 쓸 수 있다
    println!("{0}-{1}-{0}", "앞", "뒤");
    // 이름 인자와 변수 이름 직접 캡처
    println!("{who}의 점수는 {pt}점", who = name, pt = score);
    println!("{name}의 점수는 {score}점");

    // 중괄호 문자 자체는 두 번 겹쳐 쓴다
    println!("{{}} 자리에 값이 들어간다: {{{}}}", score);

    // format!은 출력하지 않고 String 값을 만든다
    let label = format!("{name}:{score}");
    // print!는 줄을 바꾸지 않는다
    print!("label = ");
    print!("[{}]", label);
    println!();

    // eprintln!은 표준 오류로 나가므로 표준 출력 비교에 들어가지 않는다
    eprintln!("진단: score = {score}");
    println!("끝");
}
