public class Main {
    public static void main(String[] args) {
        String smile = "\uD83D\uDE00";    // U+1F600, 보충 문자: 코드 유닛 2개
        String hangul = "한글";   // 한글: BMP 문자 2개

        System.out.println("length        : " + smile.length());
        System.out.println("codePointCount: " + smile.codePointCount(0, smile.length()));
        System.out.println("charAt(0)     : " + (int) smile.charAt(0));
        System.out.println("high surrogate: " + Character.isHighSurrogate(smile.charAt(0)));
        System.out.println("codePointAt(0): " + smile.codePointAt(0));
        System.out.println("reverse 보존  : " + new StringBuilder(smile).reverse().toString().equals(smile));
        String swapped = "" + smile.charAt(1) + smile.charAt(0);   // 코드 유닛 두 개의 순서를 직접 바꾼다
        System.out.println("charAt 뒤집기 : " + swapped.equals(smile));
        System.out.println("hangul length : " + hangul.length());
        System.out.println("'A' + 1       : " + ('A' + 1));
        System.out.println("(char)('A'+1) : " + (char) ('A' + 1));
    }
}
