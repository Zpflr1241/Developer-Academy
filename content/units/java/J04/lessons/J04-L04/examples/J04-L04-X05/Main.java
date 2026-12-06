public class Main {
    public static void main(String[] args) {
        String word = "abc";
        System.out.println("마지막 문자: " + word.charAt(word.length() - 1));
        System.out.println("범위 밖 접근을 시도한다");
        char c = word.charAt(word.length());   // 유효 인덱스는 0..length()-1
        System.out.println(c);
    }
}
