import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        String name = sc.next();
        int age = sc.nextInt();
        String nextAge = "" + age + 1;
        System.out.println("이름: " + name);
        System.out.println("내년 나이: " + nextAge);
    }
}
