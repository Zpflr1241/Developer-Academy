import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;
import java.util.StringTokenizer;

public class Main {
    // 입출력 부분(BufferedReader, StringTokenizer, StringBuilder)은 주어진 그대로 사용한다.
    // throws IOException은 J08에서 배울 예외 처리 문법이다. 지금은 그대로 둔다.
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        StringTokenizer st = new StringTokenizer(br.readLine()); // 한 줄을 공백 기준으로 나눈다
        int n = Integer.parseInt(st.nextToken());
        int q = Integer.parseInt(st.nextToken());

        // a[1]..a[n]에 원소를 읽어 둔다 (a[0]은 쓰지 않는다)
        int[] a = new int[n + 1];
        st = new StringTokenizer(br.readLine());
        for (int i = 1; i <= n; i++) {
            a[i] = Integer.parseInt(st.nextToken());
        }

        // 구현할 부분: 질의에 답하기 전에 한 번만 준비해 둘 것을 여기서 만든다.

        StringBuilder out = new StringBuilder();
        for (int k = 0; k < q; k++) {
            st = new StringTokenizer(br.readLine());
            int l = Integer.parseInt(st.nextToken());
            int r = Integer.parseInt(st.nextToken());

            long answer = 0; // 구현할 부분: a[l] + ... + a[r]을 구한다
            out.append(answer).append('\n');
        }
        System.out.print(out); // 모은 출력을 한 번에 내보낸다
    }
}
