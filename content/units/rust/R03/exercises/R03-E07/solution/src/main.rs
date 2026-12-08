use std::io::Read;

fn main() {
    let mut input = String::new();
    std::io::stdin().read_to_string(&mut input).expect("입력을 읽지 못했다");
    let mut tokens = input.split_whitespace();
    let n: i32 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");
    let m: i32 = tokens.next().expect("값이 부족하다").parse().expect("정수가 아니다");

    // 0은 아직 채우지 않은 칸이다. 채우는 값은 1부터 시작한다.
    let mut grid = [[0u32; 30]; 30];
    let mut r: i32 = 0;
    let mut c: i32 = 0;
    let mut dir = (0, 1); // (dr, dc): 처음에는 오른쪽

    for k in 1..=(n * m) {
        grid[r as usize][c as usize] = k as u32;

        // 다음 칸이 격자 밖이거나 이미 채워졌으면 방향을 시계 방향으로 바꾼다.
        // 경계 검사를 먼저 하고 || 의 단락 평가로 인덱스가 음수이거나 범위 밖일 때는 배열을 읽지 않는다.
        let nr = r + dir.0;
        let nc = c + dir.1;
        let blocked = nr < 0 || nr >= n || nc < 0 || nc >= m || grid[nr as usize][nc as usize] != 0;
        if blocked {
            dir = match dir {
                (0, 1) => (1, 0),
                (1, 0) => (0, -1),
                (0, -1) => (-1, 0),
                _ => (0, 1),
            };
        }
        r += dir.0;
        c += dir.1;
    }

    for row in 0..n as usize {
        for col in 0..m as usize {
            if col > 0 {
                print!(" ");
            }
            print!("{:>3}", grid[row][col]);
        }
        println!();
    }
}
