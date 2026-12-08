fn main() {
    // rev와 step_by는 범위에 붙여 쓰는 도구다. 반복자의 원리는 R11에서 다룬다.
    print!("rev:");
    for i in (0..5).rev() {
        print!(" {}", i);
    }
    println!();

    print!("step_by(3):");
    for i in (0..10).step_by(3) {
        print!(" {}", i);
    }
    println!();

    print!("(1..=10).rev().step_by(4):");
    for i in (1..=10).rev().step_by(4) {
        print!(" {}", i);
    }
    println!();

    // 인덱스는 usize다. 배열 길이에 맞춰 0..len으로 순회한다.
    let arr = [4, 8, 15, 16, 23];
    let mut sum = 0;
    for i in 0..arr.len() {
        sum += arr[i];
    }
    println!("합계: {}", sum);

    // 배열을 값으로 순회: 원소가 차례로 x에 복사된다.
    let mut max = arr[0];
    for x in arr {
        if x > max {
            max = x;
        }
    }
    println!("최댓값: {}", max);

    // continue: 이번 반복의 나머지를 건너뛴다.
    let mut odd_sum = 0;
    for n in 1..=10 {
        if n % 2 == 0 {
            continue;
        }
        odd_sum += n;
    }
    println!("1부터 10까지 홀수의 합: {}", odd_sum);
}
