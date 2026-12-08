fn describe(switch: bool, powered: bool) -> u8 {
    match (switch, powered) {
        (true, true) => 1,
        (false, _) => 0,
    }
}

fn main() {
    println!("{}", describe(true, true));
}
