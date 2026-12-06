import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStreamReader;

public class Main {
    public static void main(String[] args) throws IOException {
        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
        String line = br.readLine();
        if (line == null) {
            line = "";
        }
        System.out.println(compress(line));
    }

    static String compress(String s) {
        StringBuilder sb = new StringBuilder();
        if (s.isEmpty()) {
            return "";
        }
        char prev = s.charAt(0);
        int count = 1;
        for (int i = 1; i < s.length(); i++) {
            char c = s.charAt(i);
            if (c == prev) {
                count++;
            } else {
                sb.append(prev).append(count);
                prev = c;
                count = 1;
            }
        }
        return sb.toString(); // 마지막 런을 추가하지 않는다
    }
}
