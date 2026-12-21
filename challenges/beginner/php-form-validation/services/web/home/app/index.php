<!doctype html>
<title>Order</title>
<h1>Order a teapot</h1>
<form method="post" action="order.php">
<input type="hidden" name="product" value="teapot">
<input type="hidden" name="price" value="39">
<label>Quantity <input type="number" name="quantity" min="1" max="10" value="1"></label>
<label>Delivery
<select name="delivery">
<option value="standard">Standard, 5</option>
<option value="express">Express, 12</option>
</select></label>
<label>Message for the card <input name="message" maxlength="100"></label>
<button>Order</button>
</form>
