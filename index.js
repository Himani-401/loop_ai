
document.addEventListener('DOMContentLoaded', function() {
    const button = document.getElementById('myButton');
    
    button.addEventListener('click', function() {
        button.clickCount = (button.clickCount || 0) + 1;

        if (button.clickCount === 1) {
            document.body.style.backgroundColor = 'green';
        } else if (button.clickCount === 2) {
            const hello = document.createElement('div');
            hello.textContent = 'hello world';
            document.body.appendChild(hello);
        } else if (button.clickCount === 3) {
            const div = document.createElement('div');
            div.style.width = '100px';
            div.style.height = '100px';
            div.style.backgroundColor = 'blue';
            document.body.appendChild(div);
        } else if (button.clickCount === 4) {
            button.style.backgroundColor = 'black';
        }
    });
   
});