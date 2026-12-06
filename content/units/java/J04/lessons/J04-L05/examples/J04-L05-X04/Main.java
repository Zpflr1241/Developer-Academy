public class Main {
    public static void main(String[] args) {
        StringBuilder sb = new StringBuilder("abc");
        String text = sb;                 // StringBuilder는 String이 아니다
        System.out.println(text);
    }
}
