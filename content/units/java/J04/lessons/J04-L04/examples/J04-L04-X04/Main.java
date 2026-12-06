public class Main {
    public static void main(String[] args) {
        String smile = "😀";    // U+1F600, 보충 문자: 코드 유닛 2개
        String hangul = "한글";   // 한글: BMP 문자 2개

        System.out.println("length        : " + smile.length());
        System.out.println("codePointCount: " + smile.codePointCount(0, smile.length()));
        System.out.println("charAt(0)     : " + (int) smile.charAt(0));
        System.out.println("high surrogate: " + Character.isHighSurrogate(smile.charAt(0)));
        System.out.println("codePointAt(0): " + smile.codePointAt(0));
        System.out.println("reverse 길이  : " + new StringBuilder(smile).reverse().length());
        System.out.println("hangul length : " + hangul.length());
        System.out.println("'A' + 1       : " + ('A' + 1));
        System.out.println("(char)('A'+1) : " + (char) ('A' + 1));
    }
}
