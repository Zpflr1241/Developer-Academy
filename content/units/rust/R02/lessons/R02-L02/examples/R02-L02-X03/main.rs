fn main() {
    // 튜플: 서로 다른 타입을 묶고 .0, .1로 접근하며 let으로 구조 분해한다
    let t = (500, 6.4, 'x');
    println!("{} {} {}", t.0, t.1, t.2);
    let (a, b, c) = t;
    println!("{} {} {}", a, b, c);
    println!("{:?}", t);

    // 유닛 ()은 원소가 없는 튜플이다
    let unit = ();
    println!("{:?}", unit);

    // 배열: 길이가 타입의 일부다
    let days = [31, 28, 31, 30];
    let zeros = [0; 5];
    println!("{:?} {:?}", days, zeros);
    println!("len = {}, 첫 원소 = {}, 마지막 원소 = {}", days.len(), days[0], days[days.len() - 1]);

    let mut scores: [i32; 3] = [10, 20, 30];
    scores[1] = 99;
    println!("{:?}", scores);

    // 2차원 배열: 3행 4열
    let mut grid = [[0; 4]; 3];
    grid[1][2] = 7;
    grid[2][0] = 5;
    println!("{:?}", grid);
    println!("행 {}개, 열 {}개, grid[1][2] = {}", grid.len(), grid[0].len(), grid[1][2]);
    println!("{:#?}", (1, [2, 3]));
}
