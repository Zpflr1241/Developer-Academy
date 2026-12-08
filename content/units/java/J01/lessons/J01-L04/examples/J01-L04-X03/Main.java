import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);

        int n = sc.nextInt();            // 첫 줄의 "2"만 읽고 줄바꿈은 남겨 둔다
        String rest = sc.nextLine();     // 첫 줄의 남은 부분: 줄바꿈 앞까지라서 빈 문자열
        String line = sc.nextLine();     // 이제야 둘째 줄을 읽는다

        System.out.println("n = " + n);
        System.out.println("rest = [" + rest + "]");
        System.out.println("line = [" + line + "]");
    }
}
