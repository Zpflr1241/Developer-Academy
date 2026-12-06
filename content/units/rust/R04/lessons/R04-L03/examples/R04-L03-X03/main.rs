// 구조체 문법은 R06에서 자세히 다룬다. 여기서는 주어진 형태를 그대로 읽는다.
struct Account {
    owner: String,
    memo: String,
    balance: i64,
}

fn main() {
    // 튜플에서 한 원소만 꺼내 이동한다
    let pair = (String::from("left"), String::from("right"));
    let left = pair.0;
    println!("꺼낸 값: {}, 남은 원소: {}", left, pair.1);

    // 구조체에서 필드 하나만 이동한다. 나머지 필드는 그대로 쓸 수 있다
    let account = Account {
        owner: String::from("kim"),
        memo: String::from("생활비"),
        balance: 1500,
    };
    let owner = account.owner; // String 필드: 이동
    let balance = account.balance; // i64 필드: 복사 (L04에서 다룬다)
    println!("owner = {}, balance = {}", owner, balance);
    println!("남은 필드: memo = {}, balance = {}", account.memo, account.balance);
}
