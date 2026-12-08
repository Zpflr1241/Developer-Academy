import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int count = 0;
        int sum = 0;
        int max = Integer.MIN_VALUE;

        int value = sc.nextInt();        // 반복 전에 첫 값을 읽는다.
        while (value != -1) {            // -1은 입력의 끝을 알리는 감시값이다.
            count++;
            sum += value;
            if (value > max) {
                max = value;
            }
            value = sc.nextInt();        // 다음 값을 읽어 조건 검사로 돌아간다.
        }

        if (count == 0) {
            System.out.println("입력된 값이 없다");
        } else {
            System.out.println("개수=" + count + " 합=" + sum + " 최댓값=" + max);
        }
    }
}
