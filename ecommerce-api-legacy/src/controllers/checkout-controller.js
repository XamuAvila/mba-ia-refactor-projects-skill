const { HttpError } = require("../errors");
const { isHashable } = require("../models/password");

const BAD_REQUEST = "Bad Request";
const DATABASE_FAILURE = "Erro DB";
const STEP_FAILURES = {
  enrollment: "Erro Matrícula",
  payment: "Erro Pagamento",
  user: "Erro ao criar usuário",
};

const failWith = (message) => (cause) => {
  throw new HttpError(500, message, { cause });
};

const readCheckout = (body) => {
  const {
    usr: name,
    eml: email,
    pwd: password,
    c_id: courseId,
    card,
  } = body ?? {};
  if (!(name && email && courseId && card)) {
    return null;
  }
  return { buyer: { email, name, password }, card, courseId };
};

const createCheckoutController = ({
  courses,
  users,
  enrollments,
  paymentGateway,
}) => ({
  async create(req, res) {
    const checkout = readCheckout(req.body);
    if (!checkout) {
      res.status(400).send(BAD_REQUEST);
      return;
    }
    const { buyer, card, courseId } = checkout;

    const course = await courses
      .findActive(courseId)
      .catch(failWith(DATABASE_FAILURE));
    if (!course) {
      res.status(404).send("Curso não encontrado");
      return;
    }

    const knownUser = await users
      .findByEmail(buyer.email)
      .catch(failWith(DATABASE_FAILURE));
    const unusablePassword =
      !knownUser && buyer.password && !isHashable(buyer.password);
    if (unusablePassword || typeof card !== "string") {
      res.status(400).send(BAD_REQUEST);
      return;
    }

    if (!paymentGateway.authorize(card)) {
      res.status(400).send("Pagamento recusado");
      return;
    }

    const enrollmentId = await enrollments
      .enroll({ buyer, course })
      .catch((error) => {
        failWith(STEP_FAILURES[error.step] ?? DATABASE_FAILURE)(error);
      });
    res.status(200).json({ msg: "Sucesso", enrollment_id: enrollmentId });
  },
});

module.exports = { createCheckoutController };
