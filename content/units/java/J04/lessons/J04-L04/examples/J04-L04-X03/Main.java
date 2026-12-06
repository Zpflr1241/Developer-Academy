public class Main {
    public static void main(String[] args) {
        System.out.println("apple".compareTo("banana"));   // 첫 다른 문자 'a' - 'b'
        System.out.println("apple".compareTo("apricot"));  // 'p' - 'r'
        System.out.println("app".compareTo("apple"));      // 접두어이면 길이 차이
        System.out.println("apple".compareTo("apple"));
        System.out.println("Zebra".compareTo("apple"));    // 대문자(90) < 소문자(97)

        String input = "Yes";
        System.out.println(input.equals("yes"));
        System.out.println(input.equalsIgnoreCase("yes"));
        System.out.println(input.compareToIgnoreCase("YES"));

        String missing = null;
        System.out.println("yes".equals(missing));         // 상수를 앞에 두면 null에도 안전하다
    }
}
