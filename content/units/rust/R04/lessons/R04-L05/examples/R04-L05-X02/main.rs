// 벡터를 읽기만 하는데도 소유권을 받았으므로 결과와 함께 되돌려 준다
fn longest_len(words: Vec<String>) -> (Vec<String>, usize) {
    let mut max = 0;
    for i in 0..words.len() {
        if words[i].len() > max {
            max = words[i].len();
        }
    }
    (words, max)
}

// ch는 char(Copy)라서 호출자 쪽 변수는 그대로 남는다
fn count_containing(words: Vec<String>, ch: char) -> (Vec<String>, usize) {
    let mut count = 0;
    for i in 0..words.len() {
        if words[i].contains(ch) {
            count += 1;
        }
    }
    (words, count)
}

fn main() {
    let words = vec![
        String::from("apple"),
        String::from("kiwi"),
        String::from("banana"),
        String::from("fig"),
    ];
    let target = 'a';

    let (words, max) = longest_len(words);
    let (words, count) = count_containing(words, target);

    println!("가장 긴 단어의 길이: {}", max);
    println!("'{}'를 포함한 단어 수: {}", target, count);
    println!("벡터는 여전히 main의 것이다: {:?}", words);
}
