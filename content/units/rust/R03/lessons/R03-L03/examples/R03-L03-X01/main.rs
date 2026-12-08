// 매개변수 자리에도 패턴을 쓸 수 있다: 튜플을 받자마자 분해한다
fn len2((x, y): (i32, i32)) -> i32 {
    x * x + y * y
}

fn main() {
    // let 문의 왼쪽은 패턴이다
    let pair = (3, 4);
    let (a, b) = pair;
    println!("a={a}, b={b}, len2={}", len2(pair));

    // 중첩 튜플은 모양을 그대로 써서 한 번에 분해한다
    let seg = ((1, 2), (4, 6));
    let ((x1, y1), (x2, y2)) = seg;
    println!("dx={}, dy={}", x2 - x1, y2 - y1);

    // 고정 길이 배열: 원소 수와 같은 개수의 자리를 쓴다
    let arr = [10, 20, 30];
    let [p, q, r] = arr;
    println!("p={p}, q={q}, r={r}");

    // .. 는 나머지를 통째로 무시한다
    let [first, .., last] = [1, 2, 3, 4, 5];
    println!("first={first}, last={last}");

    // _ 는 값을 이름에 묶지 않고 버린다
    let (_, only_y) = (100, 200);
    println!("only_y={only_y}");

    // for 의 반복 변수 자리도 패턴이다 (배열을 for 에 직접 쓰면 원소가 차례로 복사되어 나온다. 그 원리인 반복자는 R11 에서 다룬다)
    let points = [(0, 5), (2, 3), (4, 1)];
    let mut total = 0;
    for (x, y) in points {
        total += x * y;
    }
    println!("total={total}");
}
