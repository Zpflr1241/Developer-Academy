import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int ints = 0;
        int others = 0;
        while (sc.hasNext()) {
            if (sc.hasNextInt()) {
                sc.nextInt();
                ints++;
            } else {
                System.out.println("정수가 아닌 토큰: " + sc.next());
                others++;
            }
        }
        System.out.println("정수 " + ints + "개, 기타 " + others + "개");
    }
}
