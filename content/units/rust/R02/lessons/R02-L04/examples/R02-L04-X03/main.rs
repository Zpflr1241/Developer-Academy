fn bump(mut n: i32) -> i32 {
    n += 1;
    println!("함수 안: n = {}", n);
    n
}

fn zero_first(mut arr: [i32; 3]) -> [i32; 3] {
    arr[0] = 0;
    println!("함수 안: arr = {:?}", arr);
    arr
}

fn swap_pair(pair: (i32, i32)) -> (i32, i32) {
    (pair.1, pair.0)
}

fn main() {
    let count = 10;
    let after = bump(count);
    println!("호출 뒤: count = {}, after = {}", count, after);

    let data = [7, 8, 9];
    let changed = zero_first(data);
    println!("호출 뒤: data = {:?}, changed = {:?}", data, changed);

    let p = (1, 2);
    let q = swap_pair(p);
    println!("p = {:?}, q = {:?}", p, q);
}
