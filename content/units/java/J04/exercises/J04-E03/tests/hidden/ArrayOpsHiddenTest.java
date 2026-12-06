import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class ArrayOpsHiddenTest {
    @Test
    @DisplayName("reversed: 짝수 길이 배열을 뒤집는다")
    void reversedEven() {
        assertArrayEquals(new int[]{4, 3, 2, 1}, ArrayOps.reversed(new int[]{1, 2, 3, 4}));
        assertArrayEquals(new int[]{2, 1}, ArrayOps.reversed(new int[]{1, 2}));
    }

    @Test
    @DisplayName("reversed: 길이 1과 빈 배열은 같은 내용의 배열을 반환한다")
    void reversedTrivialSizes() {
        assertArrayEquals(new int[]{42}, ArrayOps.reversed(new int[]{42}));
        assertArrayEquals(new int[0], ArrayOps.reversed(new int[0]));
    }

    @Test
    @DisplayName("reversed: 항상 원본과 다른 새 배열 객체를 반환한다")
    void reversedReturnsNewArray() {
        int[] one = {1};
        int[] empty = new int[0];
        assertNotSame(one, ArrayOps.reversed(one));
        assertNotSame(empty, ArrayOps.reversed(empty));
    }

    @Test
    @DisplayName("reversed: 중복 값이 있어도 위치 그대로 뒤집는다")
    void reversedWithDuplicates() {
        assertArrayEquals(new int[]{3, 3, 1, 3}, ArrayOps.reversed(new int[]{3, 1, 3, 3}));
    }

    @Test
    @DisplayName("rotatedLeft: 호출 후에도 원본 배열은 그대로다")
    void rotatedKeepsOriginal() {
        int[] original = {1, 2, 3, 4};
        ArrayOps.rotatedLeft(original, 3);
        assertArrayEquals(new int[]{1, 2, 3, 4}, original);
    }

    @Test
    @DisplayName("rotatedLeft: k가 길이와 같으면 원래 순서와 같다")
    void rotatedByLength() {
        assertArrayEquals(new int[]{1, 2, 3}, ArrayOps.rotatedLeft(new int[]{1, 2, 3}, 3));
    }

    @Test
    @DisplayName("rotatedLeft: k가 길이보다 크면 k를 길이로 나눈 나머지만큼 회전한다")
    void rotatedByMoreThanLength() {
        assertArrayEquals(new int[]{3, 1, 2}, ArrayOps.rotatedLeft(new int[]{1, 2, 3}, 5));
        assertArrayEquals(new int[]{2, 3, 4, 1}, ArrayOps.rotatedLeft(new int[]{1, 2, 3, 4}, 101));
    }

    @Test
    @DisplayName("rotatedLeft: 길이 1 배열은 어떤 k에서도 그대로다")
    void rotatedSingle() {
        assertArrayEquals(new int[]{9}, ArrayOps.rotatedLeft(new int[]{9}, 0));
        assertArrayEquals(new int[]{9}, ArrayOps.rotatedLeft(new int[]{9}, 7));
    }

    @Test
    @DisplayName("rotatedLeft: 빈 배열은 어떤 k에서도 예외 없이 빈 배열을 반환한다")
    void rotatedEmpty() {
        assertArrayEquals(new int[0], ArrayOps.rotatedLeft(new int[0], 0));
        assertArrayEquals(new int[0], ArrayOps.rotatedLeft(new int[0], 5));
    }

    @Test
    @DisplayName("rotatedLeft: 항상 원본과 다른 새 배열 객체를 반환한다")
    void rotatedReturnsNewArray() {
        int[] a = {1, 2, 3};
        assertNotSame(a, ArrayOps.rotatedLeft(a, 0));
        assertNotSame(a, ArrayOps.rotatedLeft(a, 3));
    }
}
