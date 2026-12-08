fn main() {
    let age: u8 = 40;

    // 0..=17, 18..=64만 적었다. 65 이상이 빠져 있다.
    let group = match age {
        0..=17 => "미성년",
        18..=64 => "성인",
    };
    println!("{}", group);
}
